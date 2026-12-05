import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "skills" / "pm-refine" / "scripts"

# The tests import the shared modules (`pm_tickets`, ...) directly, also when this directory runs on its own.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))


@pytest.fixture
def run(make_run):
    """run(script, *args): run a pm-refine script against the fixture product dir."""
    return make_run(SCRIPTS_DIR)
