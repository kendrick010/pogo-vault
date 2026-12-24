import json
import os
from types import SimpleNamespace

import pytest

os.environ.setdefault("GROQ_API_KEY", "test-key")

from pogo_vault.database.connection import initialize_database
from pogo_vault.database.inventory import insert_pokemon


def _agent():
    from pogo_vault.llm.agent import MAX_TOOL_ITERATIONS, PogoAgent

    return PogoAgent, MAX_TOOL_ITERATIONS


class _Call:
    def __init__(self, name: str, arguments: dict, call_id: str):
        self.id = call_id
        self.function = SimpleNamespace(name=name, arguments=json.dumps(arguments))


class _Message:
    def __init__(self, tool_calls: list[_Call] | None):
        self.role = "assistant"
        self.content = None
        self.tool_calls = tool_calls

    def model_dump(self, exclude_none: bool = False) -> dict:
        dumped = {
            "role": self.role,
            "content": self.content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments,
                    },
                }
                for call in self.tool_calls
            ]
            if self.tool_calls
            else None,
        }
        if exclude_none:
            return {key: value for key, value in dumped.items() if value is not None}
        return dumped


class _Completions:
    def __init__(self, messages: list[_Message]):
        self._messages = list(messages)
        self.seen: list[dict] = []

    def create(self, **kwargs) -> SimpleNamespace:
        self.seen.append(kwargs)
        return SimpleNamespace(choices=[SimpleNamespace(message=self._messages.pop(0))])


def _client(*messages: _Message) -> SimpleNamespace:
    return SimpleNamespace(chat=SimpleNamespace(completions=_Completions(list(messages))))


def _inventory(tmp_path):
    path = tmp_path / "inventory.db"
    initialize_database(path)
    insert_pokemon(
        path,
        [
            {
                "name": "abra",
                "cp": 100,
                "hp": 40,
                "lucky": False,
                "iv_attack": 10,
                "iv_defense": 10,
                "iv_stamina": 10,
            }
        ],
    )
    return path


def _patch(monkeypatch, client: SimpleNamespace) -> None:
    monkeypatch.setattr("pogo_vault.llm.agent.client", client)


def test_find_rules_runs_dry_run_then_returns_submitted_rules(monkeypatch, tmp_path):
    rules = {
        "include": [{"field": "name", "op": "==", "value": "abra"}],
        "exclude": [],
        "sort_by": "cp",
    }
    client = _client(
        _Message([_Call("dry_run", {"include": rules["include"]}, "call-1")]),
        _Message([_Call("submit_rules", rules, "call-2")]),
    )
    _patch(monkeypatch, client)
    PogoAgent, _ = _agent()

    found = PogoAgent(_inventory(tmp_path)).find_rules("show me abra")

    assert found == rules
    tool_messages = [
        message
        for message in client.chat.completions.seen[1]["messages"]
        if message.get("role") == "tool"
    ]
    assert json.loads(tool_messages[0]["content"])["count"] == 1
    assert tool_messages[0]["tool_call_id"] == "call-1"


def test_find_rules_sends_tool_errors_back_to_the_model(monkeypatch, tmp_path):
    rules = {"include": [], "sort_by": "cp"}
    client = _client(
        _Message([_Call("dry_run", {"include": [{"field": "shiny", "op": "==", "value": True}]}, "call-1")]),
        _Message([_Call("submit_rules", rules, "call-2")]),
    )
    _patch(monkeypatch, client)
    PogoAgent, _ = _agent()

    assert PogoAgent(_inventory(tmp_path)).find_rules("shinies") == rules
    tool_messages = [
        message
        for message in client.chat.completions.seen[1]["messages"]
        if message.get("role") == "tool"
    ]
    assert json.loads(tool_messages[0]["content"]) == {"error": "unknown field 'shiny'"}


def test_find_rules_stops_when_submit_rules_never_arrives(monkeypatch, tmp_path):
    PogoAgent, limit = _agent()
    client = _client(*[_Message(None) for _ in range(limit)])
    _patch(monkeypatch, client)

    with pytest.raises(RuntimeError, match="did not submit rules"):
        PogoAgent(_inventory(tmp_path)).find_rules("anything")

    assert len(client.chat.completions.seen) == limit