import argparse
import sqlite3
from types import SimpleNamespace

import pytest

from pogo_vault.commands.utils.inventory_check import inventory_check
from pogo_vault.commands.utils.recording_check import recording_check
from pogo_vault.database.connection import initialize_database


@pytest.fixture
def formats(monkeypatch):
    monkeypatch.setattr(
        "pogo_vault.commands.utils.recording_check.get_config",
        lambda: SimpleNamespace(supported_video_formats={".mp4", ".mov", ".m4v"}),
    )


def test_recording_check_accepts_an_existing_video(tmp_path, formats):
    path = tmp_path / "clip.MOV"
    path.write_bytes(b"")

    assert recording_check(str(path)) == path


def test_recording_check_rejects_bad_suffix_and_missing_file(tmp_path, formats):
    notes = tmp_path / "notes.txt"
    notes.write_text("nope", encoding="utf-8")
    missing = tmp_path / "gone.mp4"

    with pytest.raises(argparse.ArgumentTypeError, match="not a screen recording"):
        recording_check(str(notes))
    with pytest.raises(argparse.ArgumentTypeError, match="does not exist"):
        recording_check(str(missing))


def test_inventory_check_accepts_a_database_with_the_schema(tmp_path):
    path = tmp_path / "inventory.db"
    initialize_database(path)

    assert inventory_check(str(path)) == path


def test_inventory_check_rejects_missing_files_and_bad_schemas(tmp_path):
    missing = tmp_path / "missing.db"
    with pytest.raises(argparse.ArgumentTypeError, match="does not exist"):
        inventory_check(str(missing))

    path = tmp_path / "partial.db"
    with sqlite3.connect(path) as conn:
        conn.execute("CREATE TABLE pokemon (id INTEGER)")

    with pytest.raises(argparse.ArgumentTypeError, match="Missing columns"):
        inventory_check(str(path))
