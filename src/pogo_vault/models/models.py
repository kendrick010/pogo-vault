"""
Shared data models.
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class PokemonIV:
    attack: int | None = None
    defense: int | None = None
    stamina: int | None = None

    def validate(self) -> list[str]:
        errors = []

        for name in ("attack", "defense", "stamina"):
            value = getattr(self, name)

            if value is not None and not 0 <= value <= 15:
                errors.append(f"{name} IV must be between 0 and 15")

        return errors


@dataclass
class Appraisal:
    cp: int | None = None
    hp: int | None = None
    ivs: PokemonIV | None = None
    lucky: bool = False


@dataclass
class PokemonStats:
    base_attack: int
    base_defense: int
    base_stamina: int


@dataclass
class Pokemon:
    """One row of the inventory. A field is None when it couldn't be read."""

    source: Path
    appraisal: Appraisal | None = None
    stats: PokemonStats | None = None
    name: str | None = None

    @property
    def needs_review(self) -> bool:
        return bool(self.validate()) or any(
            value is None
            for value in (
                self.name,
                self.appraisal.cp if self.appraisal else None,
                self.appraisal.hp if self.appraisal else None,
                self.appraisal.ivs.attack if self.appraisal else None,
                self.appraisal.ivs.defense if self.appraisal else None,
                self.appraisal.ivs.stamina if self.appraisal else None,
                self.stats.base_attack if self.stats else None,
                self.stats.base_defense if self.stats else None,
                self.stats.base_stamina if self.stats else None,
            )
        )

    def validate(self) -> list[str]:
        errors = self.appraisal.ivs.validate()

        if self.appraisal.lucky:
            for name in ("attack", "defense", "stamina"):
                value = getattr(self.appraisal.ivs, name)

                if value is not None and value < 12:
                    errors.append(f"Lucky Pokémon has invalid {name} IV: {value}")

        if self.appraisal.cp is not None and self.appraisal.cp < 10:
            errors.append("CP cannot be below 10")

        if self.appraisal.hp is not None and self.appraisal.hp < 10:
            errors.append("HP cannot be below 10")

        return errors
