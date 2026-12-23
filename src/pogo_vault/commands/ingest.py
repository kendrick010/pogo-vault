"""Turn screen recordings into inventory rows."""

from __future__ import annotations

import argparse
from pathlib import Path

from pogo_vault.commands.utils.recording_check import recording_check
from pogo_vault.config import get_config


def add_ingest_parser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "ingest",
        help="Record pokemon from appraisal screen recordings.",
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
    frames_dir = workspace / recording_path.stem

    # Check if frames_dir exists
    # True -> read_appraisal_card() -> build Pokemon model -> save to csv row
    # False - > run extract() -> build... -> save...

    # Between every build run .validate() and report any errors





    

    # video_path = args.path
    # pokemon_stats = load_pokemon()

    # with tempfile.TemporaryDirectory() as tmp:
    #     for frame in extract(str(video_path), tmp):
    #         iv = read_ivs(frame)
    #         appraisals = read_screen(frame)

    #         # Populate other reference values (e.g. CP, base stats, etc.)
    #         name = appraisals.name
    #         if name is not None:
    #             stats = pokemon_stats.get(name, None)
    #             if not stats:
    #                 continue

    #             pokemon = Pokemon(
    #                 source=WORKSPACE_DIR / frame.name,
    #                 name=name,
    #                 hp = appraisals.hp,
    #                 lucky=appraisals.lucky,
    #                 iv=iv,
    #                 max_cp=stats["max_cp"],
    #                 base_attack=stats["stats"]["base_attack"],
    #                 base_defense=stats["stats"]["base_defense"],
    #                 base_stamina=stats["stats"]["base_stamina"]
    #             )

    #             # Validate
    #             if pokemon.needs_review() or pokemon.validate():
    #                 continue

    #             WORKSPACE_DIR.mkdir(exist_ok=True)
    #             shutil.copy(frame, pokemon.source)

    return 1
