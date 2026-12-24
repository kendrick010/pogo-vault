"""Turn structured rules into an in-game search string.

Tokens are from the Pokémon GO Hub search-bar cheat sheet. Not checked against the live game.
"""

from __future__ import annotations

LUCKY = "lucky:"
AND = "&"
NOT = "!"

# Guide: "<rating><stat>", e.g. "4HP", "0attack". Stamina is the HP stat.
STAT_TOKEN = {"iv_attack": "attack", "iv_defense": "defense", "iv_stamina": "HP"}

# Guide: IV number (0-15) -> star rating (0-4).
def iv_to_star(iv: int) -> int:
    if not 0 <= iv <= 15:
        raise ValueError("IV must be between 0 and 15")

    if iv == 0:
        return 0
    if iv <= 5:
        return 1
    if iv <= 10:
        return 2
    if iv <= 14:
        return 3
    return 4


def _term(cond: dict, negate: bool) -> str:
    field, op, value = cond["field"], cond["op"], cond["value"]
    prefix = NOT if negate else ""

    if field == "lucky" and op == "==" and isinstance(value, bool):
        # Lucky is only searchable positively; "!" negates it.
        if value == negate:
            return NOT + LUCKY if not negate else LUCKY
        return LUCKY if not negate else NOT + LUCKY

    if field == "name" and op == "==":
        return prefix + str(value).lower()

    if field in STAT_TOKEN and op == "==":
        star = iv_to_star(value)
        return f"{prefix}{star}{STAT_TOKEN[field]}"

    if field == "cp" and op == ">=":
        return f"{prefix}cp{value}-"
    if field == "cp" and op == "<=":
        return f"{prefix}cp-{value}"
    if field == "cp" and op == "==":
        return f"{prefix}cp{value}"

    raise ValueError(f"cannot express {field} {op} {value!r} in the search bar")


def compile_rules(rules: dict) -> str:
    """Render include and exclude conditions as one search string.

    sort_by isn't part of the search bar, so it's ignored here.
    """
    terms = [_term(c, negate=False) for c in rules.get("include", [])]
    terms += [_term(c, negate=True) for c in rules.get("exclude", [])]
    if not terms:
        raise ValueError("rules have no conditions")

    return AND.join(terms)