"""Read name and health appraisals from screenshot (most consistent
and safest values).
"""

import re
from dataclasses import dataclass

import cv2
import numpy as np
import pytesseract
from numpy.typing import NDArray

Image = NDArray[np.uint8]


@dataclass
class ScreenText:
    name: str | None
    hp: int | None
    lucky: bool = False


def find_hp_line(img: Image) -> tuple[int, int]:
    """Return (y, width) of the green HP bar, the anchor for name and HP.

    Assumes that all pokemon are fully healed in storage.
    """
    b, g, r = (img[..., i].astype(int) for i in range(3))
    green = (g > 200) & (r < 150) & (b > 140) & (b < 210)
    count, _, stats, _ = cv2.connectedComponentsWithStats(green.astype(np.uint8))

    lines = [
        s for s in stats[1:count] if s[2] > img.shape[1] * 0.35 and s[2] > 15 * s[3]
    ]
    if not lines:
        raise ValueError("HP bar not found")
    best = max(lines, key=lambda s: s[2])

    return int(best[1]), int(best[2])


def ocr(gray: Image, config: str) -> str:
    """Upscale a crop and run Tesseract on it."""
    big = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    big = cv2.copyMakeBorder(big, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    return pytesseract.image_to_string(big, config=config).strip()


def read_screen(path: str) -> ScreenText:
    """Read name and health appraisals from one screenshot/frame."""
    img = cv2.imread(path)
    if img is None:
        raise ValueError(f"cannot read {path}")

    y, width = find_hp_line(img)
    x0, x1 = int(img.shape[1] * 0.12), int(img.shape[1] * 0.88)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    above = gray[y - int(width * 0.33) : y - int(width * 0.02), x0:x1]
    lines = ocr(above, "--psm 6").splitlines()

    # The name is the line closest to the HP bar, skipping the lucky label.
    lucky = any("LUCKY" in ln.upper() for ln in lines)
    names = [
        ln.strip()
        for ln in lines
        if "LUCKY" not in ln.upper() and re.search(r"[A-Za-z]{3}", ln)
    ]

    # Drop stray symbols picked up from the edit-pencil icon.
    name = (
        re.sub(r"(\s+\S{1,2}|[^A-Za-z0-9.'♀♂ -])+$", "", names[-1]) if names else None
    )

    middle = slice(int(img.shape[1] * 0.3), int(img.shape[1] * 0.7))
    below = gray[y + int(width * 0.025) : y + int(width * 0.12), middle]
    match = re.search(r"/\s*(\d+)\s*HP", ocr(below, "--psm 7"), re.IGNORECASE)
    hp = int(match.group(1)) if match else None

    return ScreenText(name, hp, lucky)
