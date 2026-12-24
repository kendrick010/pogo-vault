from pathlib import Path

import pytest

from pogo_vault.mechanics import calculate_cp, estimate_cpm
from pogo_vault.models.models import Appraisal, PokemonIV
from pogo_vault.models.pokemon_builder import PokemonBuilder
from pogo_vault.reference.loader import load_cpm

RAW_STATS = {"stats": {"attack": 120, "defense": 90, "stamina": 100}}


@pytest.fixture(scope="module")
def cpms() -> dict[float, float]:
    return load_cpm()


def _appraisal(**ivs) -> Appraisal:
    values = {"attack": 15, "defense": 14, "stamina": 10, **ivs}
    return Appraisal(hp=80, ivs=PokemonIV(**values), lucky=False)


def test_build_sets_cp_from_hp_and_ivs(cpms):
    appraisal = _appraisal()
    source = Path("frames/goodra.png")

    pokemon = PokemonBuilder.build("Goodra", source, appraisal, RAW_STATS, cpms)

    cpm = estimate_cpm(80, 100, 10, cpms)
    assert pokemon.name == "Goodra"
    assert pokemon.source == source
    assert pokemon.stats.base_attack == 120
    assert pokemon.stats.base_defense == 90
    assert pokemon.stats.base_stamina == 100
    assert appraisal.cp == calculate_cp(120, 90, 100, 15, 14, 10, cpm)
    assert pokemon.appraisal is appraisal
    assert pokemon.needs_review is False


def test_build_requires_all_three_ivs(cpms):
    with pytest.raises(ValueError, match="all three IVs"):
        PokemonBuilder.build(
            "Goodra", Path("x.png"), _appraisal(attack=None), RAW_STATS, cpms
        )


def test_build_rejects_hp_that_matches_no_level(cpms):
    appraisal = _appraisal()
    appraisal.hp = 9
    with pytest.raises(ValueError, match="HP cannot be below 10"):
        PokemonBuilder.build("Goodra", Path("x.png"), appraisal, RAW_STATS, cpms)


def test_build_rejects_a_lucky_pokemon_with_a_low_iv(cpms):
    appraisal = _appraisal(stamina=11)
    appraisal.lucky = True
    with pytest.raises(ValueError, match="Invalid Pokémon Goodra"):
        PokemonBuilder.build("Goodra", Path("x.png"), appraisal, RAW_STATS, cpms)