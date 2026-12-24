import argparse
import sqlite3
from pathlib import Path


def inventory_check(value: str) -> Path:
    """argparse type: accept only valid inventory SQLite files."""
    path = Path(value)

    if not path.is_file():
        raise argparse.ArgumentTypeError(f"File does not exist: {path}")

    try:
        with sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True) as conn:
            cursor = conn.execute("PRAGMA table_info(pokemon)")
            columns = {row[1] for row in cursor.fetchall()}

    except sqlite3.Error as exc:
        raise argparse.ArgumentTypeError(
            f"Invalid SQLite database: {path} ({exc})"
        ) from exc

    required_columns = {
        "id",
        "name",
        "cp",
        "hp",
        "lucky",
        "iv_attack",
        "iv_defense",
        "iv_stamina",
    }

    missing = required_columns - columns
    if missing:
        raise argparse.ArgumentTypeError(
            f"Invalid inventory schema. Missing columns: {', '.join(sorted(missing))}"
        )

    return path