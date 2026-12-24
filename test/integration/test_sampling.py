"""Integration check: read_ivs, read_screen and CP against the guide JSON files.

Each screenshot fixtures/screenshots/<name>.png has its true appraisal values in
fixtures/screenshots/guides/<name>.json.
"""

from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path

import pytest

from pogo_vault.ingestion.bars import read_ivs
from pogo_vault.ingestion.ocr import read_screen
from pogo_vault.mechanics import calculate_cp, estimate_cpm
from pogo_vault.reference.loader import load_cpm

ROOT = Path(__file__).parents[1] / "fixtures" / "screenshots"
GUIDES = ROOT / "guides"

CP_TOLERANCE = 0.10  # calculated CP may differ from the true CP by up to 10%


def _norm(name: str) -> str:
    """Uppercase alphanumerics only, so case and punctuation don't matter."""
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def _cases() -> list[tuple[str, Path, dict]]:
    """(name, screenshot path, guide dict) for every guide file."""
    cases = []
    for guide in sorted(GUIDES.glob("*.json")):
        data = json.loads(guide.read_text(encoding="utf-8"))
        cases.append((guide.stem, ROOT / f"{guide.stem}.png", data))
    return cases


CASES = _cases()
IDS = [c[0] for c in CASES]


def _ivs(iv) -> tuple[int, int, int]:
    """Return (attack, defense, stamina) from whatever read_ivs returns."""
    values = dataclasses.astuple(iv) if dataclasses.is_dataclass(iv) else tuple(iv)
    return tuple(int(v) for v in values[:3])


@pytest.fixture(scope="module")
def cpms() -> dict[float, float]:
    return load_cpm()


def test_every_screenshot_has_a_guide_and_back():
    assert ROOT.is_dir(), f"screenshot folder not found: {ROOT}"
    # Match the extension case-insensitively, so .PNG counts too.
    pngs = {p.stem for p in ROOT.iterdir() if p.suffix.lower() == ".png"}
    guides = {g.stem for g in GUIDES.glob("*.json")}
    assert pngs == guides, (
        f"in {ROOT}: missing guide for {sorted(pngs - guides)}, "
        f"missing png for {sorted(guides - pngs)}"
    )


@pytest.mark.parametrize("name, png, guide", CASES, ids=IDS)
def test_read_ivs_matches_guide(name, png, guide):
    if not png.exists():
        pytest.skip(f"{png.name} not found")
    got = _ivs(read_ivs(str(png)))
    want = (guide["attack"], guide["defense"], guide["stamina"])
    assert got == want, f"{name}: read {got}, guide {want}"


@pytest.mark.parametrize("name, png, guide", CASES, ids=IDS)
def test_read_screen_matches_guide(name, png, guide):
    if not png.exists():
        pytest.skip(f"{png.name} not found")
    text = read_screen(str(png))
    assert text.hp == guide["hp"], f"{name}: hp read {text.hp}, guide {guide['hp']}"
    assert text.name is not None and _norm(text.name) == _norm(guide["name"]), (
        f"{name}: name read {text.name!r}, guide {guide['name']!r}"
    )
    assert text.lucky == guide["lucky"], f"{name}: lucky read {text.lucky}, guide {guide['lucky']}"


@pytest.mark.parametrize("name, png, guide", CASES, ids=IDS)
def test_calculated_cp(name, png, guide, cpms):
    if not png.exists():
        pytest.skip(f"{png.name} not found")
    if not all(k in guide for k in ("base_attack", "base_defense", "base_stamina")):
        pytest.skip(f"{name}: guide has no base stats")

    ivs = _ivs(read_ivs(str(png)))
    hp = read_screen(str(png)).hp
    base_atk, base_def, base_sta = guide["base_attack"], guide["base_defense"], guide["base_stamina"]

    # Same path the builder takes: estimate the CPM from the HP window, then compute CP.
    cpm = estimate_cpm(hp, base_sta, ivs[2], cpms)
    calc = calculate_cp(base_atk, base_def, base_sta, ivs[0], ivs[1], ivs[2], cpm)

    assert calc == guide["cp"]
