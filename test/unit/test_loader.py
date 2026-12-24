import pytest
import requests

from pogo_vault.reference.loader import fetch_json, load_pokemon


class _Response:
    def __init__(self, payload, *, fail: bool = False):
        self.payload = payload
        self.fail = fail

    def raise_for_status(self):
        if self.fail:
            raise requests.HTTPError("bad status")

    def json(self):
        return self.payload


def test_fetch_json_returns_the_payload(monkeypatch):
    monkeypatch.setattr(
        "pogo_vault.reference.loader.requests.get",
        lambda url, timeout: _Response([{"url": url, "timeout": timeout}]),
    )

    assert fetch_json("https://example.test/stats") == [
        {"url": "https://example.test/stats", "timeout": 30}
    ]


def test_fetch_json_raises_on_http_error(monkeypatch):
    monkeypatch.setattr(
        "pogo_vault.reference.loader.requests.get",
        lambda url, timeout: _Response([], fail=True),
    )

    with pytest.raises(requests.HTTPError):
        fetch_json("https://example.test/stats")


def test_load_pokemon_keeps_the_normal_form(monkeypatch):
    payload = [
        {
            "pokemon_name": "Castform",
            "pokemon_id": 351,
            "form": "Normal",
            "base_attack": "139",
            "base_defense": "139",
            "base_stamina": "172",
        },
        {
            "pokemon_name": "Castform",
            "pokemon_id": 351,
            "form": "Sunny",
            "base_attack": "1",
            "base_defense": "2",
            "base_stamina": "3",
        },
        {
            "pokemon_name": "Pikachu",
            "pokemon_id": 25,
            "form": "Normal",
            "base_attack": "112",
            "base_defense": "96",
            "base_stamina": "111",
        },
    ]
    monkeypatch.setattr("pogo_vault.reference.loader.fetch_json", lambda url: payload)

    loaded = load_pokemon()

    assert set(loaded) == {"castform", "pikachu"}
    assert loaded["castform"]["stats"] == {
        "attack": 139,
        "defense": 139,
        "stamina": 172,
    }
    assert loaded["pikachu"]["dex_num"] == 25
    assert loaded["pikachu"]["name"] == "Pikachu"


def test_load_pokemon_overwrites_a_non_normal_form_with_normal(monkeypatch):
    payload = [
        {
            "pokemon_name": "Castform",
            "pokemon_id": 351,
            "form": "Sunny",
            "base_attack": "1",
            "base_defense": "2",
            "base_stamina": "3",
        },
        {
            "pokemon_name": "Castform",
            "pokemon_id": 351,
            "form": "Normal",
            "base_attack": "10",
            "base_defense": "20",
            "base_stamina": "30",
        },
    ]
    monkeypatch.setattr("pogo_vault.reference.loader.fetch_json", lambda url: payload)

    assert load_pokemon()["castform"]["stats"]["attack"] == 10
