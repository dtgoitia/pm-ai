from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parents[2] / "skills" / "pm-capture"


@pytest.fixture
def run(make_run):
    """run(script, *args): run a pm-capture script against the fixture product dir."""
    return make_run(SKILL_DIR / "scripts")
