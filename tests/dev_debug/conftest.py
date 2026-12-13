import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "skills" / "dev-debug" / "scripts"

BUG = """---
id: {id}
title: Crash on save
type: bug
status: {status}
created_at: 2026-12-13T10:00:00+01:00
related_to: []
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Steps to reproduce

1. Save an empty file.

## Expected vs. actual behaviour

Expected an empty file on disk; the editor crashes instead.

## Findings

<!-- written by /dev-debug: the divergence and what causes it -->

## Open questions

## Notes / history
"""


@pytest.fixture
def run(make_run):
    """run(script, *args): run a dev-debug script against the fixture product dir."""
    return make_run(SCRIPTS_DIR)


@pytest.fixture
def write_bug(write_ticket):
    """write_bug(status="reported", id="B-0001"): write a bug ticket from the bug template's sections."""

    def write(status: str = "reported", id: str = "B-0001") -> Path:
        return write_ticket(f"{id}-crash-on-save.md", BUG.format(id=id, status=status))

    return write


@pytest.fixture
def run_stdin(product):
    """run_stdin(text, script, *args): run a dev-debug script with `text` on stdin."""

    def run(text: str, script: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SCRIPTS_DIR / script), "--product-dir", str(product), *args],
                              input=text, capture_output=True, text=True, check=False)

    return run
