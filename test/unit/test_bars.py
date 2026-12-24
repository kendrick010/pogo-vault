from pathlib import Path

import cv2
import numpy as np
import pytest

from pogo_vault.ingestion.bars import GREY, ORANGE, RED, find_bars, near, read_ivs

WIDTH = 400
BAR_X = 80
BAR_W = 200
BAR_H = 16
BAR_YS = (120, 160, 200)


def _bgr(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    return (rgb[2], rgb[1], rgb[0])


def _bars(fills: list[float], *, perfect: bool = False) -> np.ndarray:
    image = np.zeros((WIDTH, WIDTH, 3), dtype=np.uint8)
    filled = _bgr(RED if perfect else ORANGE)
    empty = _bgr(GREY)
    for y, fraction in zip(BAR_YS, fills, strict=True):
        cut = round(BAR_W * fraction)
        image[y : y + BAR_H, BAR_X : BAR_X + cut] = filled
        image[y : y + BAR_H, BAR_X + cut : BAR_X + BAR_W] = empty
    return image


def test_near_matches_pixels_inside_the_tolerance():
    orange = _bgr(ORANGE)
    image = np.zeros((2, 2, 3), dtype=np.uint8)
    image[0, 0] = orange
    image[0, 1] = (orange[0] + 20, orange[1], orange[2])
    image[1, 0] = (orange[0] + 21, orange[1], orange[2])

    mask = near(image, ORANGE)

    assert mask[0, 0]
    assert mask[0, 1]
    assert not mask[1, 0]
    assert not mask[1, 1]


def test_find_bars_returns_the_aligned_trio_top_to_bottom():
    image = _bars([1, 2 / 3, 0])
    mask = near(image, ORANGE) | near(image, RED) | near(image, GREY)
    # A same-shaped bar that is not stacked with the trio must be ignored.
    mask[40:56, 250:450] = True

    bars = find_bars(mask)

    assert [bar[1] for bar in bars] == list(BAR_YS)


def test_find_bars_requires_exactly_one_trio():
    image = np.zeros((WIDTH, WIDTH, 3), dtype=np.uint8)
    mask = near(image, GREY)
    with pytest.raises(ValueError, match="found 0"):
        find_bars(mask)

    stacked = _bars([1, 1, 1])
    stacked[240 : 240 + BAR_H, BAR_X : BAR_X + BAR_W] = _bgr(GREY)
    mask = near(stacked, ORANGE) | near(stacked, GREY)
    with pytest.raises(ValueError, match="found 2"):
        find_bars(mask)


def test_read_ivs_rounds_each_bar_to_a_0_through_15_value(tmp_path: Path):
    path = tmp_path / "appraisal.png"
    cv2.imwrite(str(path), _bars([1, 10 / 15, 0], perfect=True))

    ivs = read_ivs(str(path))

    assert (ivs.attack, ivs.defense, ivs.stamina) == (15, 10, 0)


def test_read_ivs_rejects_an_unreadable_image(tmp_path: Path):
    missing = tmp_path / "missing.png"
    with pytest.raises(ValueError, match="cannot read"):
        read_ivs(str(missing))
