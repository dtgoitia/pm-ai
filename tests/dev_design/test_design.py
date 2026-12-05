"""design.py: the deterministic part of /dev-design.

  check <ID>     JSON: product ticket criteria, current proposal, product verification notes
  write <ID>     replace the Proposed implementation with stdin, if it covers every criterion and has no tasks
  finish <ID>    designing_implementation -> implementation_designed -> tasking_up
  unclear <ID>   stdin questions -> product ticket's Open questions; product ticket back to clarifying;
                 implementation ticket deleted
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "skills" / "dev-design" / "scripts"
SCRIPT = "design.py"

PRODUCT = """---
id: F-0001
title: a
type: feature
status: in_progress
---

## Problem

p

## Acceptance criteria

- [ ] F-0001-1: parses
- [ ] F-0001-2: reads well

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- captured
"""

GOOD = """Parser in `scripts/parse.py`.

### Checks

- F-0001-1: `pytest tests/test_parse.py`
- F-0001-2: not deterministically checkable: wording
"""


@pytest.fixture
def setup(product):
    ticket = product / "tickets" / "F-0001-a.md"
    ticket.write_text(PRODUCT, encoding="utf-8")
    (product / "implementations").mkdir()
    path = product / "implementations" / "F-0001.md"

    def write(status="designing_implementation", proposal="", product_notes=""):
        path.write_text(
            f"---\nproduct_ticket: F-0001\nstatus: {status}\nimplementation_verification_failures: 0\n"
            f"product_verification_failures: 0\n---\n\n# Implementation of F-0001\n\n"
            f"## Proposed implementation\n\n{proposal}\n\n## Tasks\n\n- [x] 1. old task\n\n"
            f"## Implementation verification notes\n\nNo errors found\n\n"
            f"## Product verification notes\n\n{product_notes}\n",
            encoding="utf-8")
        return path, ticket

    return write


def call(product, command, stdin=""):
    return subprocess.run([sys.executable, str(SCRIPTS_DIR / SCRIPT), "--product-dir", str(product), command, "F-0001"],
                          input=stdin, capture_output=True, text=True, check=False)


def status_of(path) -> str:
    return next(line for line in path.read_text().splitlines() if line.startswith("status:")).split(": ")[1]


def test_check_reports_criteria_and_a_first_pass(setup, product):
    setup()

    result = call(product, "check")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["criteria"] == [{"id": "F-0001-1", "text": "parses"}, {"id": "F-0001-2", "text": "reads well"}]
    assert report["loop_back"] is False
    assert report["proposed_implementation"] == ""


def test_check_reports_a_loop_back(setup, product):
    setup(proposal=GOOD, product_notes="- F-0001-1: check fails")

    report = json.loads(call(product, "check").stdout)

    assert report["loop_back"] is True
    assert report["product_verification_notes"] == "- F-0001-1: check fails"
    assert "### Checks" in report["proposed_implementation"]


@pytest.mark.parametrize("command", ["check", "write", "finish", "unclear"])
def test_refuses_any_status_but_designing_implementation(setup, product, command):
    path, ticket = setup(status="tasking_up")
    before = (path.read_text(), ticket.read_text())

    result = call(product, command, stdin=GOOD)

    assert result.returncode == 1
    assert "F-0001 is tasking_up" in result.stderr
    assert (path.read_text(), ticket.read_text()) == before


def test_write_replaces_only_the_proposed_implementation(setup, product):
    path, _ = setup(proposal="old design", product_notes="- F-0001-1: fails")
    before = path.read_text()

    result = call(product, "write", stdin=GOOD)

    assert result.returncode == 0, result.stderr
    assert path.read_text() == before.replace("old design\n", GOOD)


def test_write_refuses_an_uncovered_criterion(setup, product):
    path, _ = setup()
    before = path.read_text()

    result = call(product, "write", stdin=GOOD.replace("- F-0001-2: not deterministically checkable: wording\n", ""))

    assert result.returncode == 1
    assert "F-0001-2 is neither covered" in result.stderr
    assert path.read_text() == before


def test_write_refuses_tasks(setup, product):
    setup()

    result = call(product, "write", stdin=GOOD + "\n- [ ] 1. write the parser\n")

    assert result.returncode == 1
    assert "tasks" in result.stderr


def test_finish_moves_to_tasking_up(setup, product):
    path, _ = setup(proposal=GOOD)

    result = call(product, "finish")

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["status: F-0001 designing_implementation -> implementation_designed",
                                          "status: F-0001 implementation_designed -> tasking_up"]
    assert status_of(path) == "tasking_up"


def test_finish_refuses_an_incomplete_design(setup, product):
    path, _ = setup(proposal="no checks yet")

    result = call(product, "finish")

    assert result.returncode == 1
    assert status_of(path) == "designing_implementation"


def test_unclear_sends_the_product_ticket_back_to_clarifying(setup, product):
    path, ticket = setup()

    result = call(product, "unclear", stdin="Should errors be fatal?\n\nWhich formats count?\n")

    assert result.returncode == 0, result.stderr
    text = ticket.read_text()
    assert status_of(ticket) == "clarifying"
    assert ("<!-- what keeps this ticket at \"clarifying\" -->\n\n- Should errors be fatal?\n- Which formats count?\n\n"
            "## Notes / history") in text
    assert not path.exists()


def test_unclear_without_questions_is_refused(setup, product):
    path, ticket = setup()

    result = call(product, "unclear", stdin="\n")

    assert result.returncode == 1
    assert path.exists()
    assert status_of(ticket) == "in_progress"
