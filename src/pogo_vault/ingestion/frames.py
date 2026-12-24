"""Pull one frame per Pokémon from a screen recording.

A frame is kept when it shows a readable appraisal card (name, HP and IVs)
and the same card shows on two samples in a row.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from pogo_vault.ingestion.bars import read_ivs
from pogo_vault.ingestion.ocr import read_screen
from pogo_vault.models.models import Appraisal


@dataclass
class FrameAppraisal:
    name: str | None
    appraisal: Appraisal
    source: Path | None = None

    def __eq__(self, other: object) -> bool:
        """Same Pokémon if name, HP and IVs match. `source` is ignored."""
        if not isinstance(other, FrameAppraisal):
            return NotImplemented
        return (self.name, self.appraisal.hp, self.appraisal.ivs) == (
            other.name, other.appraisal.hp, other.appraisal.ivs
        )


def sampled_frames(video: Path, every: float) -> Iterator[tuple[float, np.ndarray]]:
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


def read_appraisal_card(frame: np.ndarray, scratch: Path) -> FrameAppraisal | None:
    """Return readable appraisal card, else None."""
    probe = scratch / "probe.png"
    cv2.imwrite(str(probe), frame)

    try:
        text = read_screen(str(probe))
        ivs = read_ivs(str(probe))
    except ValueError:
        return None

    if text.name is None or text.hp is None:
        return None

    return FrameAppraisal(
        name=text.name,
        appraisal=Appraisal(hp=text.hp, lucky=text.lucky, ivs=ivs),
    )


def extract(video: Path, out_dir: Path, every: float = 0.2) -> list[FrameAppraisal]:
    """Save one frame per distinct Pokémon, in order of appearance."""
    import tempfile

    saved: list[FrameAppraisal] = []
    last_kept = candidate = None
    with tempfile.TemporaryDirectory() as scratch:
        for seconds, frame in sampled_frames(video, every):
            card = read_appraisal_card(frame, Path(scratch))
            if card is None:
                candidate = None
                continue

            # same card on two samples in a row
            if card == candidate and card != last_kept:
                path = out_dir / f"{card.name}_{seconds:06.2f}s.png"
                cv2.imwrite(str(path), frame)

                card.source = path
                saved.append(card)
                last_kept = card

            candidate = card

    return saved
