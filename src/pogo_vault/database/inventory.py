"""Inventory database operations."""

import sqlite3
from pathlib import Path


def insert_pokemon(db_path: Path, rows: list[dict]) -> None:
    """Insert Pokémon into the inventory database."""
    if not rows:
        return

    with sqlite3.connect(db_path) as conn:
        conn.executemany(
            """
            INSERT INTO pokemon (
                name, cp, hp, lucky,
                iv_attack, iv_defense, iv_stamina
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    row["name"],
                    row["cp"],
                    row["hp"],
                    int(row["lucky"]),
                    row["iv_attack"],
                    row["iv_defense"],
                    row["iv_stamina"],
                )
                for row in rows
            ],
        )
