import pytest

from pogo_vault.database.connection import initialize_database
from pogo_vault.database.dry_run import dry_run
from pogo_vault.database.inventory import insert_pokemon

ROWS = [
    {
        "name": "abra",
        "cp": 100,
        "hp": 40,
        "lucky": False,
        "iv_attack": 10,
        "iv_defense": 10,
        "iv_stamina": 10,
    },
    {
        "name": "zubat",
        "cp": 500,
        "hp": 80,
        "lucky": True,
        "iv_attack": 15,
        "iv_defense": 15,
        "iv_stamina": 15,
    },
    {
        "name": "pidgey",
        "cp": 20,
        "hp": 30,
        "lucky": False,
        "iv_attack": 0,
        "iv_defense": 1,
        "iv_stamina": 2,
    },
]


def _db(tmp_path):
    path = tmp_path / "inventory.db"
    initialize_database(path)
    insert_pokemon(path, ROWS)
    return path


def test_insert_pokemon_does_nothing_for_an_empty_batch(tmp_path):
    path = tmp_path / "missing.db"
    insert_pokemon(path, [])
    assert not path.exists()


def test_dry_run_counts_every_match_and_limits_the_sample(tmp_path):
    result = dry_run(_db(tmp_path), include=[], sort_by="cp", limit=2)

    assert result["count"] == 3
    assert [row["name"] for row in result["sample"]] == ["zubat", "abra"]
    assert result["sample"][0]["lucky"] is True
    assert result["sample"][1]["lucky"] is False


def test_dry_run_filters_include_and_exclude(tmp_path):
    result = dry_run(
        _db(tmp_path),
        include=[
            {"field": "name", "op": "==", "value": "ABRA"},
            {"field": "cp", "op": ">=", "value": "100"},
        ],
        exclude=[{"field": "lucky", "op": "==", "value": True}],
    )

    assert result["count"] == 1
    assert result["sample"][0]["name"] == "abra"
    assert result["sample"][0]["iv_attack"] == 10


def test_dry_run_sorts_by_name_and_iv_total(tmp_path):
    path = _db(tmp_path)

    by_name = dry_run(path, include=[], sort_by="name", limit=10)
    by_iv = dry_run(path, include=[], sort_by="iv_total", limit=10)

    assert [row["name"] for row in by_name["sample"]] == ["abra", "pidgey", "zubat"]
    assert [row["name"] for row in by_iv["sample"]] == ["zubat", "abra", "pidgey"]


def test_dry_run_rejects_unknown_sort_field_and_operator(tmp_path):
    path = _db(tmp_path)

    with pytest.raises(ValueError, match="unknown sort"):
        dry_run(path, include=[], sort_by="hp")
    with pytest.raises(ValueError, match="unknown field"):
        dry_run(path, include=[{"field": "shiny", "op": "==", "value": True}])
    with pytest.raises(ValueError, match="unknown operator"):
        dry_run(path, include=[{"field": "cp", "op": "~~", "value": 1}])
