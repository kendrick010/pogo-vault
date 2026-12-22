"""
Shared data models.
"""

from pydantic import Field
from pydantic.dataclasses import dataclass


@dataclass
class PokemonIV:
    attack: int | None = Field(default=None, ge=0, le=15)
    defense: int | None = Field(default=None, ge=0, le=15)
    stamina: int | None = Field(default=None, ge=0, le=15)


@dataclass
class Pokemon:
    """One row of the inventory. A field is None when it couldn't be read."""

    source: str  # screenshot/frame, establishes uniqueness
    name: str | None = None
    cp: int | None = Field(default=None, ge=0)
    hp: int | None = Field(default=None, ge=0)
    lucky: bool = False
    iv: PokemonIV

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
