import pytest

from pogo_vault.rule_compiler import AND, LUCKY, NOT, compile_rules, iv_to_star


@pytest.mark.parametrize(
    ("iv", "star"),
    [
        (0, 0),
        (1, 1),
        (5, 1),
        (6, 2),
        (10, 2),
        (11, 3),
        (14, 3),
        (15, 4),
    ],
)
def test_iv_to_star_boundaries(iv, star):
    assert iv_to_star(iv) == star


@pytest.mark.parametrize("iv", [-1, 16])
def test_iv_to_star_rejects_out_of_range(iv):
    with pytest.raises(ValueError, match="between 0 and 15"):
        iv_to_star(iv)


def test_compile_include_and_exclude():
    rules = {
        "include": [
            {"field": "name", "op": "==", "value": "Goodra"},
            {"field": "iv_attack", "op": "==", "value": 15},
            {"field": "iv_defense", "op": "==", "value": 0},
            {"field": "iv_stamina", "op": "==", "value": 7},
            {"field": "cp", "op": ">=", "value": 1500},
            {"field": "lucky", "op": "==", "value": True},
        ],
        "exclude": [
            {"field": "name", "op": "==", "value": "Ditto"},
            {"field": "cp", "op": "<=", "value": 100},
            {"field": "cp", "op": "==", "value": 2500},
        ],
        "sort_by": "cp",
    }

    assert compile_rules(rules) == AND.join(
        [
            "goodra",
            "4attack",
            "0defense",
            "2HP",
            "cp1500-",
            LUCKY,
            f"{NOT}ditto",
            f"{NOT}cp-100",
            f"{NOT}cp2500",
        ]
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [(True, LUCKY), (False, NOT + LUCKY)],
)
def test_lucky_token_follows_the_boolean_value(value, expected):
    # The lucky token is chosen from the boolean itself. Exclude uses the
    # same token as include for that value.
    for key in ("include", "exclude"):
        rules = {key: [{"field": "lucky", "op": "==", "value": value}]}
        assert compile_rules(rules) == expected


def test_compile_rules_requires_a_condition():
    with pytest.raises(ValueError, match="no conditions"):
        compile_rules({})


def test_compile_rules_rejects_unsupported_conditions():
    rules = {"include": [{"field": "hp", "op": ">=", "value": 100}]}
    with pytest.raises(ValueError, match="cannot express"):
        compile_rules(rules)
