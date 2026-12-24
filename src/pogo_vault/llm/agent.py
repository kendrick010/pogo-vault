"""Groq-powered agent."""

import json
import sqlite3
from functools import partial
from pathlib import Path

from pogo_vault.database.dry_run import dry_run
from pogo_vault.llm.client import client, MODEL
from pogo_vault.llm.prompts import SYSTEM_PROMPT
from pogo_vault.llm.tools import TOOL_DEFINITIONS


MAX_TOOL_ITERATIONS = 8


class PogoAgent:
    def __init__(self, db_path: Path) -> None:
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.available_functions = {
            "dry_run": partial(dry_run, db_path),
        }

    def find_rules(self, user_message: str) -> dict:
        """Run the agent until it calls submit_rules, then return those rules."""
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_TOOL_ITERATIONS):
            response = client.chat.completions.create(
                model=MODEL,
                messages=self.messages,
                tools=TOOL_DEFINITIONS,
                tool_choice="auto",
                temperature=0.2,
            )
            message = response.choices[0].message
            self.messages.append(message.model_dump(exclude_none=True))

            if not message.tool_calls:
                self.messages.append({
                    "role": "user",
                    "content": "Call submit_rules with the final rules.",
                })
                continue

            for call in message.tool_calls:
                if call.function.name == "submit_rules":
                    return json.loads(call.function.arguments)
                result = self._run_tool(call.function.name, call.function.arguments)
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result),
                })

        raise RuntimeError("agent did not submit rules")

    def _run_tool(self, name: str, raw_args: str):
        func = self.available_functions.get(name)
        if func is None:
            return {"error": f"unknown tool {name}"}

        try:
            return func(**json.loads(raw_args or "{}"))
        except (KeyError, TypeError, ValueError, sqlite3.Error) as e:
            return {"error": str(e)}