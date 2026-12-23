import math


def calculate_cp(
    base_attack: int,
    base_defense: int,
    base_stamina: int,
    iv_attack: int,
    iv_defense: int,
    iv_stamina: int,
    cpm: float,
) -> int:
    """
    Calculate pokemon CP
    FLOOR(
        (
            (atk + atkIV)               # Total Attack
            * SQRT(def + defIV)         # Square root of total Defense
            * SQRT(sta + staIV)         # Square root of total Stamina
            * (cpm ^ 2)                 # CP multiplier squared
        ) / 10                          # Divide by 10
    )
    """
    attack = base_attack + iv_attack
    defense = base_defense + iv_defense
    stamina = base_stamina + iv_stamina

    cp = (attack * math.sqrt(defense) * math.sqrt(stamina) * (cpm**2)) / 10

    # Floor the result and enforce a minimum CP of 10.
    return max(10, math.floor(cp))
