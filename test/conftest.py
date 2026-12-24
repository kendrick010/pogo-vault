from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def screenshots() -> Path:
    return FIXTURES / "screenshots"


@pytest.fixture
def recordings() -> Path:
    return FIXTURES / "recording"