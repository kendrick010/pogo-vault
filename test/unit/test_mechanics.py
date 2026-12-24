import math

import pytest

from pogo_vault.mechanics import calculate_cp, calculate_cpm, calculate_hp


def test_calculate_cp_floors_the_formula():
    cp = calculate_cp(100, 80, 90, 15, 10, 5, 0.5)
    attack = 115
    defense = 90
    stamina = 95
    expected = math.floor(
        (attack * math.sqrt(defense) * math.sqrt(stamina) * 0.25) / 10
    )
    assert cp == expected
    assert isinstance(cp, int)


def test_calculate_cp_has_a_floor_of_10():
    assert calculate_cp(1, 1, 1, 0, 0, 0, 0.01) == 10


def test_calculate_hp_floors_and_enforces_minimum():
    assert calculate_hp(100, 15, 0.5) == 57
    assert calculate_hp(1, 0, 0.1) == 10


def test_calculate_cpm_inverts_hp_when_the_division_is_exact():
    cpm = calculate_cpm(115, 100, 15)
    assert cpm == 1
    assert calculate_hp(100, 15, cpm) == 115


def test_calculate_cpm_rejects_impossible_inputs():
    with pytest.raises(ValueError, match="Total stamina"):
        calculate_cpm(20, 0, 0)
    with pytest.raises(ValueError, match="HP cannot be less than 10"):
        calculate_cpm(9, 100, 0)
