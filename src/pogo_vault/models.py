"""
Shared data models.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class PokemonIV:
    attack: int | None
    defense: int | None
    stamina: int | None

    def validate(self) -> list[str]:
        errors = []

        for name, value in (
            ("attack", self.attack),
            ("defense", self.defense),
            ("stamina", self.stamina),
        ):
            if value is not None and not 0 <= value <= 15:
                errors.append(f"{name} IV must be between 0 and 15")

        return errors


@dataclass(frozen=True)
class Pokemon:
    """One row of the inventory. A field is None when it couldn't be read."""

    source: str  # screenshot/frame, establishes uniqueness
    cp: int | None
    hp: int | None
    iv: PokemonIV

    # Populated from reference/api
    max_cp: int
    base_attack: int
    base_defense: int
    base_stamina: int

    name: str | None = None
    lucky: bool = False

    @property
    def needs_review(self) -> bool:
        values = (self.name, self.cp, self.hp, self.attack, self.defense, self.stamina)
        return any(v is None for v in values)

    @property
    def iv_percent(self) -> float | None:
        ivs = (self.attack, self.defense, self.stamina)
        if any(v is None for v in ivs):
            return None

        return round(sum(ivs) / 45 * 100, 1)

    def validate(self) -> list[str]:
        errors = self.iv.validate()

        # Lucky pokemon have a minimum IV floor of 12/12/12
        if self.lucky:
            for name, value in (
                ("attack", self.iv.attack),
                ("defense", self.iv.defense),
                ("stamina", self.iv.stamina),
            ):
                if value is not None and value < 12:
                    errors.append(f"Lucky Pokémon has invalid {name} IV: {value}")

        if self.cp is not None:
            if self.cp < 10:
                errors.append("CP cannot be below 10")
            if self.cp > self.max_cp:
                errors.append("CP exceeds max possible pokemon")

        if self.hp is not None and self.hp < 10:
            errors.append("HP cannot be below 10")

        return errors
