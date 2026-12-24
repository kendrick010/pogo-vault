"""Sample screen recordings save them into inventory rows."""

from __future__ import annotations

import argparse
import sqlite3
import requests
from datetime import datetime
from pathlib import Path

from pogo_vault.commands.utils.recording_check import recording_check
from pogo_vault.config import get_config
from pogo_vault.database import insert_pokemon, initialize_database
from pogo_vault.ingestion.frames import extract
from pogo_vault.reference.loader import load_pokemon, load_cpm
from pogo_vault.models.models import Pokemon
from pogo_vault.models.pokemon_builder import PokemonBuilder


def _row(pokemon: Pokemon) -> dict:
    return {
        "name": pokemon.name,
        "cp": pokemon.appraisal.cp,
        "hp": pokemon.appraisal.hp,
        "lucky": pokemon.appraisal.lucky,
        "iv_attack": pokemon.appraisal.ivs.attack,
        "iv_defense": pokemon.appraisal.ivs.defense,
        "iv_stamina": pokemon.appraisal.ivs.stamina,
    }


def add_ingest_parser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "ingest",
        help="Ingest and save pokemon from appraisal screen recordings.",
    )
    parser.add_argument(
        "recording",
        type=recording_check,
        help="Screen recording path.",
    )


def run_ingest(args: argparse.Namespace) -> int:
    """Write one CSV row per settled frame. Returns 1 if any row needs review."""
    recording_path = Path(args.recording)
    workspace = get_config().workspace_dir

    frames_dir = workspace / (
        f"{recording_path.stem}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}"
    )
    frames_dir.mkdir(parents=True, exist_ok=True)

    try:
        frame_appraisals = extract(recording_path, frames_dir)
        pokemon_stats = load_pokemon()
        cpm = load_cpm()
    except (ValueError, FileNotFoundError, OSError) as exc:
        print(f"Error processing recording: {exc}")
        return 1
    except requests.exceptions.RequestException as exc:
        print(f"Network or connection error: {exc}")
        return 1

    rows = []

    for appraisal_card in frame_appraisals:
        name = appraisal_card.name
        if name is None:
            continue
        stats = pokemon_stats.get(name.lower())
        if not stats:
            continue

        try:
            pokemon = PokemonBuilder.build(
                name=stats["name"],
                source=appraisal_card.source,
                appraisal=appraisal_card.appraisal,
                raw_stats=stats,
                cpms=cpm
            )
            rows.append(_row(pokemon))
        except ValueError as exc:
            print(exc)
            return 1

    db_path = frames_dir / "inventory.db"

    try:
        initialize_database(db_path)
        insert_pokemon(db_path, rows)
    except sqlite3.Error as exc:
        print(f"Database error: {exc}")
        return 1

    print(f"Saved {len(rows)} Pokemon to {db_path}")

    return 0
