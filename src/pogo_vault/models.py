"""
Shared data models.
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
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


@dataclass(frozen=True)
class Appraisal:
    cp: int | None = None
    hp: int | None = None
    ivs: PokemonIV | None = None
    lucky: bool = False


@dataclass(frozen=True)
class PokemonStats:
    max_cp: int
    base_attack: int
    base_defense: int
    base_stamina: int


@dataclass(frozen=True)
class Pokemon:
    """One row of the inventory. A field is None when it couldn't be read."""

    source: Path
    appraisal: Appraisal | None = None
    stats: PokemonStats | None = None
    name: str | None = None

    @property
    def needs_review(self) -> bool:
        values = (
            self.name,
            self.appraisal.cp,
            self.appraisal.hp,
            self.appraisal.ivs.attack,
            self.appraisal.ivs.defense,
            self.appraisal.ivs.stamina,
        )

        return any(v is None for v in values) or bool(self.validate())

    @property
    def iv_percent(self) -> float | None:
        ivs = (
            self.appraisal.ivs.attack,
            self.appraisal.ivs.defense,
            self.appraisal.ivs.stamina,
        )

        if any(v is None for v in ivs):
            return None

        return round(sum(v for v in ivs if v is not None) / 45 * 100, 1)

    def validate(self) -> list[str]:
        errors = self.appraisal.ivs.validate()

        if self.appraisal.lucky:
            for name in ("attack", "defense", "stamina"):
                value = getattr(self.appraisal.ivs, name)

                if value is not None and value < 12:
                    errors.append(f"Lucky Pokémon has invalid {name} IV: {value}")

        if self.appraisal.cp is not None:
            if self.appraisal.cp < 10:
                errors.append("CP cannot be below 10")

            if self.stats and self.appraisal.cp > self.stats.max_cp:
                errors.append("CP exceeds max possible pokemon")

        if self.appraisal.hp is not None and self.appraisal.hp < 10:
            errors.append("HP cannot be below 10")

        return errors
