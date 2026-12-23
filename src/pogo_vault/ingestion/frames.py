"""Pull one frame per Pokémon from a screen recording.

A frame is kept when it shows a readable appraisal card (name, HP and IVs)
and the same card shows on two samples in a row. Timing
and motion don't matter, so taps of any speed work.

Usage: python frames.py RECORDING.MP4 OUT_DIR [--every SECONDS]
"""

import argparse
from collections.abc import Iterator
from pathlib import Path

import cv2
import numpy as np

from bars import read_ivs
from ocr import read_screen


def sampled_frames(video: str, every: float) -> Iterator[tuple[float, np.ndarray]]:
    """Yield (seconds, frame) every `every` seconds, one frame in memory at a time."""
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        raise ValueError(f"cannot open {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(fps * every))
    i = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if i % step == 0:
                yield i / fps, frame
            i += 1
    finally:
        cap.release()


def read_card(frame: np.ndarray, scratch: Path):
    """Return (name, hp, ivs) if the frame shows a readable appraisal card, else None."""
    probe = scratch / "probe.png"
    cv2.imwrite(str(probe), frame)
    try:
        text = read_screen(str(probe))
        ivs = read_ivs(str(probe))
    except ValueError:
        return None
    if text.name is None or text.hp is None:
        return None
    return text.name, text.hp, ivs


def extract(video: str, out_dir: Path, every: float = 0.2) -> list[Path]:
    """Save one frame per distinct Pokémon, in order of appearance."""
    import tempfile

    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    last_kept = candidate = None
    with tempfile.TemporaryDirectory() as scratch:
        for seconds, frame in sampled_frames(video, every):
            card = read_card(frame, Path(scratch))
            if card is None:
                candidate = None
                continue
            if (
                card == candidate and card != last_kept
            ):  # same card on two samples in a row
                path = out_dir / f"{card[0]}_{seconds:06.2f}s.png"
                cv2.imwrite(str(path), frame)
                saved.append(path)
                last_kept = card
            candidate = card
    return saved


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="Save one frame per Pokémon in a recording."
    )
    ap.add_argument("video")
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--every", type=float, default=0.2, help="seconds between samples")
    a = ap.parse_args()
    paths = extract(a.video, a.out_dir, a.every)
    print(f"saved {len(paths)} frames to {a.out_dir}")
