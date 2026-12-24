from pathlib import Path

import cv2
import numpy as np
import pytest

from pogo_vault.ingestion.ocr import find_hp_line, ocr, read_screen

GREEN = (180, 230, 40)  # BGR; matches the HP-bar color window


def _screen() -> np.ndarray:
    image = np.zeros((400, 500, 3), dtype=np.uint8)
    image[200:206, 40:420] = GREEN
    return image


def test_find_hp_line_returns_the_widest_green_bar():
    image = _screen()
    image[80:86, 40:250] = GREEN

    y, width = find_hp_line(image)

    assert (y, width) == (200, 380)


def test_find_hp_line_raises_when_no_bar_is_present():
    image = np.zeros((400, 500, 3), dtype=np.uint8)
    with pytest.raises(ValueError, match="HP bar not found"):
        find_hp_line(image)


def test_ocr_upscales_and_returns_stripped_text(monkeypatch):
    seen = {}

    def fake_image_to_string(image, config):
        seen["shape"] = image.shape
        seen["config"] = config
        return "  Pikachu  "

    monkeypatch.setattr(
        "pogo_vault.ingestion.ocr.pytesseract.image_to_string",
        fake_image_to_string,
    )

    gray = np.full((10, 20), 255, dtype=np.uint8)
    assert ocr(gray, "--psm 6") == "Pikachu"
    assert seen["config"] == "--psm 6"
    assert seen["shape"] == (60, 80)


def test_read_screen_parses_name_lucky_flag_and_hp(tmp_path: Path, monkeypatch):
    path = tmp_path / "screen.png"
    cv2.imwrite(str(path), _screen())

    def fake_ocr(_gray, config):
        if config == "--psm 6":
            return "LUCKY\nCharizard!\nPsyduck x"
        return "hp 90 / 151 HP"

    monkeypatch.setattr("pogo_vault.ingestion.ocr.ocr", fake_ocr)

    text = read_screen(str(path))

    assert text.name == "Psyduck"
    assert text.hp == 151
    assert text.lucky is True


def test_read_screen_returns_empty_fields_when_ocr_has_no_match(
    tmp_path: Path, monkeypatch
):
    path = tmp_path / "screen.png"
    cv2.imwrite(str(path), _screen())
    monkeypatch.setattr("pogo_vault.ingestion.ocr.ocr", lambda _gray, _config: "??")

    text = read_screen(str(path))

    assert text.name is None
    assert text.hp is None
    assert text.lucky is False


def test_read_screen_rejects_an_unreadable_image(tmp_path: Path):
    missing = tmp_path / "missing.png"
    with pytest.raises(ValueError, match="cannot read"):
        read_screen(str(missing))
