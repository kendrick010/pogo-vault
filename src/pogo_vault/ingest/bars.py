"""Read IVs from Pokemon GO appraisal screenshots.

Output: (attack, defense, hp) per image, or REVIEW if the bars can't be located.
"""

from src.pogo_vault.models import PokemonIV

from itertools import combinations

import cv2
import numpy as np
from numpy.typing import NDArray

RGB = tuple[int, int, int]
Box = tuple[int, int, int, int]  # x, y, width, height in pixels
IVs = tuple[int, int, int]  # attack, defense, hp (each 0-15)
Mask = NDArray[np.bool_]  # True where a pixel matches

ORANGE: RGB = (243, 165, 75)  # filled, IV below 15
RED: RGB = (226, 126, 133)  # filled, IV of exactly 15
GREY: RGB = (226, 226, 228)  # empty part of a bar


def read_ivs(path: str) -> IVs:
    """Return the three IVs shown in one screenshot.

    Raises ValueError if the image can't be read or the bars aren't found.
    """
    img = cv2.imread(path)
    if img is None:
        raise ValueError(f"cannot read {path}")

    filled = near(img, ORANGE) | near(img, RED)
    bar = filled | near(img, GREY)

    ivs = []
    for x, y, w, h in find_bars(bar):
        row = y + h // 2
        fraction = filled[row, x : x + w].sum() / bar[row, x : x + w].sum()
        ivs.append(int(round(15 * fraction)))

    return PokemonIV(*ivs)


def near(img: NDArray[np.uint8], rgb: RGB, tol: int = 20) -> Mask:
    """Match pixels within `tol` of a color on every channel."""
    return (np.abs(img.astype(int) - rgb[::-1]) <= tol).all(axis=2)


def find_bars(mask: Mask) -> tuple[Box, Box, Box]:
    """Locate three stacked, equal-width, evenly spaced bars anywhere on screen."""
    short = min(mask.shape)  # sizes are relative to the screen's short side

    # close the gaps between segments so each bar is one shape.
    gap = max(3, int(short * 0.012)) | 1
    joined = cv2.morphologyEx(
        mask.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((1, gap), np.uint8)
    )
    _, _, stats, _ = cv2.connectedComponentsWithStats(joined)

    # keep shapes that look like a bar: wide, thin and mostly solid. then sort
    boxes: list[Box] = [
        tuple(int(v) for v in s[:4])
        for s in stats[1:]
        if s[2] > short * 0.15  # wide enough
        and 8 < s[2] / s[3] < 25  # width to height ratio
        and s[4] > 0.8 * s[2] * s[3]  # fills its bounding box
    ]
    boxes.sort(key=lambda b: b[1])

    # find and filter for true IV bars
    found = []
    for trio in combinations(boxes, 3):
        xs, ys, ws = [b[0] for b in trio], [b[1] for b in trio], [b[2] for b in trio]
        tol = 0.03 * ws[0]
        d1, d2 = ys[1] - ys[0], ys[2] - ys[1]
        if (
            max(xs) - min(xs) <= tol  # check left-aligned
            and max(ws) - min(ws) <= tol  # check same width
            and abs(d1 - d2) <= tol  # check evenly spaced
            and 0 < d1 < ws[0] * 0.5  # check close together
        ):
            found.append(trio)

    if len(found) != 1:
        raise ValueError(f"expected one set of 3 bars, found {len(found)}")
    return found[0]
