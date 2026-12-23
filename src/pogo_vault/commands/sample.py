"""Sample screen recordings into still appraisal frames."""

from __future__ import annotations

import argparse
from pathlib import Path

from pogo_vault.commands.utils.recording_check import recording_check
from pogo_vault.config import get_config
from pogo_vault.ingestion.frames import extract


def add_sample_parser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "sample",
        help="Read pokemon from appraisal screen recordings.",
    )
    parser.add_argument(
        "recording",
        type=recording_check,
        help="Screen recording path.",
    )


def run_sample_frames(args: argparse.Namespace) -> int:
    """Parse each recording frame and save still appraisal frames."""
    recording_path = Path(args.recording)
    workspace = get_config().workspace_dir
    frames_dir = workspace / recording_path.stem

    try:
        extract(recording_path, frames_dir)
    except (ValueError, FileNotFoundError, OSError) as exc:
        print(f"Error processing recording: {exc}")
        return 1

    return 0
