from pathlib import Path

import pytest

from pogo_vault.models.models import Appraisal, Pokemon, PokemonIV, PokemonStats


def _pokemon(**overrides) -> Pokemon:
    appraisal = overrides.pop(
        "appraisal",
        Appraisal(cp=100, hp=50, ivs=PokemonIV(15, 14, 13), lucky=False),
    )
    stats = overrides.pop("stats", PokemonStats(100, 100, 100))
    fields = {
        "source": Path("frame.png"),
        "appraisal": appraisal,
        "stats": stats,
        "name": "goodra",
    }
    fields.update(overrides)
    return Pokemon(**fields)


def test_iv_validation_accepts_none_and_in_range_values():
    assert PokemonIV(0, 15, None).validate() == []


@pytest.mark.parametrize("name", ["attack", "defense", "stamina"])
@pytest.mark.parametrize("value", [-1, 16])
def test_iv_validation_rejects_out_of_range_values(name, value):
    ivs = PokemonIV(**{name: value})
    assert ivs.validate() == [f"{name} IV must be between 0 and 15"]


def test_complete_pokemon_needs_no_review():
    pokemon = _pokemon()
    assert pokemon.validate() == []
    assert pokemon.needs_review is False


def test_missing_fields_need_review_without_validation_errors():
    pokemon = _pokemon(name=None, appraisal=Appraisal(hp=40, ivs=PokemonIV(1, 2, 3)))
    assert pokemon.validate() == []
    assert pokemon.needs_review is True


def test_low_cp_and_hp_are_invalid():
    pokemon = _pokemon(appraisal=Appraisal(cp=9, hp=9, ivs=PokemonIV(15, 15, 15)))
    assert pokemon.validate() == ["CP cannot be below 10", "HP cannot be below 10"]
    assert pokemon.needs_review is True


def test_lucky_pokemon_require_ivs_of_at_least_12():
    pokemon = _pokemon(
        appraisal=Appraisal(cp=100, hp=50, ivs=PokemonIV(12, 11, 15), lucky=True)
    )
    assert pokemon.validate() == ["Lucky Pokémon has invalid defense IV: 11"]


def test_lucky_floor_iv_is_valid():
    pokemon = _pokemon(
        appraisal=Appraisal(cp=100, hp=50, ivs=PokemonIV(12, 12, 12), lucky=True)
    )
    assert pokemon.validate() == []
