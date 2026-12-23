"""Sample screen recordings into still appraisal frames."""

from __future__ import annotations

import argparse

from pogo_vault.commands.utils.recording_check import recording_check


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

    return 1
