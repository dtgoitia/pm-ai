"""debug_ticket.py: the deterministic steps of /dev-debug on a bug ticket.

Criteria:
  F-0023-3: /dev-debug moves a `reported` bug to `debugging`; it also resumes a bug already
            `debugging`, and refuses any other status.
  F-0023-4: /dev-debug writes the divergence and its cause into the bug ticket's Findings section.
  F-0023-5: /dev-debug creates the fix ticket (a feature ticket for a user-visible divergence, a
            technical ticket for a non-functional one), linked to the bug through `related_to` on
            both tickets.
  F-0023-6: /dev-debug sets the bug to `understood` once Findings is written and the fix ticket exists.
"""

import json
import subprocess
import sys

import pytest

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "scripts"))
from pm_tickets import parse_frontmatter  # noqa: E402

SCRIPT = "debug_ticket.py"


def status(path) -> str:
    return parse_frontmatter(path.read_text(encoding="utf-8"))["status"]


# --- start (F-0023-3) ----------------------------------------------------------


def test_F_0023_3_start_moves_reported_to_debugging(run, write_bug):
    path = write_bug("reported")

    result = run(SCRIPT, "start", "B-0001")

    assert result.returncode == 0, result.stderr
    assert status(path) == "debugging"
    assert "reported -> debugging" in result.stdout


def test_F_0023_3_start_resumes_debugging(run, write_bug):
    path = write_bug("debugging")
    before = path.read_text()

    result = run(SCRIPT, "start", "B-0001")

    assert result.returncode == 0, result.stderr
    assert path.read_text() == before
    assert "resum" in result.stdout


@pytest.mark.parametrize("other", ["understood", "deprecated", "idea", "ready"])
def test_F_0023_3_start_refuses_other_statuses(run, write_bug, other):
    path = write_bug(other)
    before = path.read_text()

    result = run(SCRIPT, "start", "B-0001")

    assert result.returncode == 1
    assert other in result.stderr
    assert path.read_text() == before


def test_F_0023_3_start_refuses_a_non_bug(run, write_ticket):
    path = write_ticket("F-0001-x.md", id="F-0001", type="feature", status="reported")
    before = path.read_text()

    result = run(SCRIPT, "start", "F-0001")

    assert result.returncode == 1
    assert "not a bug" in result.stderr
    assert path.read_text() == before


def test_F_0023_3_start_unknown_id(run, write_bug):
    write_bug()

    result = run(SCRIPT, "start", "B-0009")

    assert result.returncode == 2
    assert "B-0009 not found" in result.stderr


def test_F_0023_3_check_reports_the_bug(run, write_bug):
    write_bug("debugging")

    result = run(SCRIPT, "check", "B-0001")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["id"] == "B-0001"
    assert report["status"] == "debugging"
    assert report["findings_written"] is False
    assert report["fix_tickets"] == []


# --- findings (F-0023-4) -------------------------------------------------------


def test_F_0023_4_findings_replace_the_section_body(run_stdin, write_bug):
    path = write_bug("debugging")

    result = run_stdin("The writer closes the file twice.\n\nCause: `save()` calls `close()` again.\n",
                       SCRIPT, "findings", "B-0001")

    assert result.returncode == 0, result.stderr
    text = path.read_text()
    assert ("## Findings\n\nThe writer closes the file twice.\n\nCause: `save()` calls `close()` again.\n\n"
            "## Open questions\n") in text
    assert "<!-- written by /dev-debug" not in text
    assert "## Steps to reproduce\n\n1. Save an empty file.\n" in text


def test_F_0023_4_findings_written_again_replace_the_previous_ones(run_stdin, write_bug):
    path = write_bug("debugging")
    run_stdin("First guess.\n", SCRIPT, "findings", "B-0001")

    run_stdin("Second, better guess.\n", SCRIPT, "findings", "B-0001")

    text = path.read_text()
    assert "First guess." not in text
    assert "## Findings\n\nSecond, better guess.\n\n## Open questions" in text


def test_F_0023_4_check_sees_written_findings(run, run_stdin, write_bug):
    write_bug("debugging")
    run_stdin("The cause.\n", SCRIPT, "findings", "B-0001")

    report = json.loads(run(SCRIPT, "check", "B-0001").stdout)

    assert report["findings_written"] is True


@pytest.mark.parametrize("other", ["reported", "understood"])
def test_F_0023_4_findings_only_while_debugging(run_stdin, write_bug, other):
    path = write_bug(other)
    before = path.read_text()

    result = run_stdin("The cause.\n", SCRIPT, "findings", "B-0001")

    assert result.returncode == 1
    assert path.read_text() == before


def test_F_0023_4_findings_refuse_empty_text(run_stdin, write_bug):
    path = write_bug("debugging")
    before = path.read_text()

    result = run_stdin("  \n\n", SCRIPT, "findings", "B-0001")

    assert result.returncode == 1
    assert "empty" in result.stderr
    assert path.read_text() == before


# --- fix (F-0023-5) ------------------------------------------------------------


@pytest.mark.parametrize(("kind", "prefix"), [("feature", "F"), ("technical", "T")])
def test_F_0023_5_fix_creates_a_linked_ticket(run_stdin, write_bug, write_ticket, product, kind, prefix):
    bug = write_bug("debugging")
    write_ticket(f"{prefix}-0004-older.md", id=f"{prefix}-0004", type=kind, status="done")

    result = run_stdin("Saving an empty file crashes the editor (B-0001).\n",
                       SCRIPT, "fix", "B-0001", kind, "--title", "Save empty files")

    assert result.returncode == 0, result.stderr
    fix = product / "tickets" / f"{prefix}-0005-save-empty-files.md"
    assert fix.is_file()
    assert f"{prefix}-0005" in result.stdout
    fm = parse_frontmatter(fix.read_text())
    assert fm["id"] == f"{prefix}-0005"
    assert fm["title"] == "Save empty files"
    assert fm["type"] == kind
    assert fm["status"] == "idea"
    assert fm["created_at"]
    assert fm["related_to"] == ["B-0001"]
    assert parse_frontmatter(bug.read_text())["related_to"] == [f"{prefix}-0005"]
    assert "## Problem\n\nSaving an empty file crashes the editor (B-0001).\n\n## Proposed behaviour" in fix.read_text()


def test_F_0023_5_fix_without_problem_text(run_stdin, write_bug, product):
    write_bug("debugging")

    result = run_stdin("", SCRIPT, "fix", "B-0001", "feature", "--title", "Save empty files")

    assert result.returncode == 0, result.stderr
    assert (product / "tickets" / "F-0001-save-empty-files.md").is_file()


def test_F_0023_5_fix_is_listed_by_check(run, run_stdin, write_bug):
    write_bug("debugging")
    run_stdin("", SCRIPT, "fix", "B-0001", "technical", "--title", "Faster save")

    report = json.loads(run(SCRIPT, "check", "B-0001").stdout)

    assert [(t["id"], t["type"]) for t in report["fix_tickets"]] == [("T-0001", "technical")]


@pytest.mark.parametrize("kind", ["question", "bug"])
def test_F_0023_5_fix_is_feature_or_technical(run_stdin, write_bug, ticket_names, kind):
    write_bug("debugging")

    result = run_stdin("", SCRIPT, "fix", "B-0001", kind, "--title", "Save empty files")

    assert result.returncode != 0
    assert ticket_names() == ["B-0001-crash-on-save.md"]


@pytest.mark.parametrize("other", ["reported", "understood"])
def test_F_0023_5_fix_only_while_debugging(run_stdin, write_bug, ticket_names, other):
    write_bug(other)

    result = run_stdin("", SCRIPT, "fix", "B-0001", "feature", "--title", "Save empty files")

    assert result.returncode == 1
    assert ticket_names() == ["B-0001-crash-on-save.md"]


# --- finish (F-0023-6) ---------------------------------------------------------


def test_F_0023_6_finish_sets_understood(run, run_stdin, write_bug):
    bug = write_bug("debugging")
    run_stdin("The cause.\n", SCRIPT, "findings", "B-0001")
    run_stdin("", SCRIPT, "fix", "B-0001", "feature", "--title", "Save empty files")

    result = run(SCRIPT, "finish", "B-0001")

    assert result.returncode == 0, result.stderr
    assert status(bug) == "understood"
    assert "debugging -> understood" in result.stdout


def test_F_0023_6_finish_refuses_without_findings(run, run_stdin, write_bug):
    bug = write_bug("debugging")
    run_stdin("", SCRIPT, "fix", "B-0001", "feature", "--title", "Save empty files")

    result = run(SCRIPT, "finish", "B-0001")

    assert result.returncode == 1
    assert "Findings" in result.stderr
    assert status(bug) == "debugging"


def test_F_0023_6_finish_refuses_without_a_fix_ticket(run, run_stdin, write_bug, write_ticket):
    bug = write_bug("debugging")
    run_stdin("The cause.\n", SCRIPT, "findings", "B-0001")
    write_ticket("Q-0001-q.md", id="Q-0001", type="question", status="idea", related_to=["B-0001"])

    result = run(SCRIPT, "finish", "B-0001")

    assert result.returncode == 1
    assert "fix ticket" in result.stderr
    assert status(bug) == "debugging"


@pytest.mark.parametrize("other", ["reported", "understood"])
def test_F_0023_6_finish_only_while_debugging(run, write_bug, other):
    bug = write_bug(other)

    result = run(SCRIPT, "finish", "B-0001")

    assert result.returncode == 1
    assert status(bug) == other
