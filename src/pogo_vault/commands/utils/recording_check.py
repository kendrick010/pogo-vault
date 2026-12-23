import argparse
from pathlib import Path

from pogo_vault.config import get_config


def recording_check(value: str) -> Path:
    """argparse type: accept only existing screen recordings."""
    path = Path(value)
    formats = get_config().supported_video_formats

    if path.suffix.lower() not in formats:
        raise argparse.ArgumentTypeError(
            f"{value} is not a screen recording ({', '.join(formats)})"
        )
    if not path.is_file():
        raise argparse.ArgumentTypeError(f"{value} does not exist")

    return path
