import math


def calculate_hp(
    base_stamina: int,
    iv_stamina: int,
    cpm: float,
) -> int:
    """
    Calculate HP by multiplying total stamina by CPM.
    Floor the result and enforce a minimum HP of 10.
    """
    return max(10, math.floor((base_stamina + iv_stamina) * cpm))


def calculate_cpm(
    hp: int,
    base_stamina: int,
    iv_stamina: int,
) -> float:
    """
    Rearranged the HP equation to estimate CPM.
    """

    if base_stamina + iv_stamina <= 0:
        raise ValueError("Total stamina must be greater than zero.")

    if hp < 10:
        raise ValueError("HP cannot be less than 10.")

    return hp / (base_stamina + iv_stamina)
