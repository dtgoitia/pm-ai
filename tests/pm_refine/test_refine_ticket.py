"""refine_ticket.py: check a ticket against the ready gate and move it along.

  check <ID>   JSON report: sections and what's missing to be ready
  start <ID>   idea -> clarifying (clarifying stays)
  ready <ID>   clarifying/idea -> ready or ready_but_blocked, only if the
               gate passes: Problem and Proposed behaviour filled in, at least
               one acceptance criterion, no open questions

Only `idea` and `clarifying` tickets can be refined. The user's approval is
the skill's job; the script enforces the rest.
"""

import json
from pathlib import Path

import pytest
from pm_tickets import parse_frontmatter

SCRIPT = "refine_ticket.py"

COMPLETE = {
    "problem": "Users can't get their data out.",
    "behaviour": "An *Export* button downloads the report as CSV.",
    "criteria": "- [ ] the CSV has one row per report line\n- [ ] the header row names every column",
    "questions": "<!-- what keeps this ticket at \"clarifying\" -->",
}


def body(problem="", behaviour="", criteria="", questions="", behaviour_heading="Proposed behaviour"):
    return (
        f"## Problem\n\n{problem}\n\n"
        f"## {behaviour_heading}\n\n{behaviour}\n\n"
        f"## Acceptance criteria\n\n{criteria}\n\n"
        f"## Open questions\n\n{questions}\n\n"
        "## Notes / history\n"
    )


def write(write_ticket, ticket_id="F-0001", status="clarifying", extra="", **sections):
    text = (f"---\nid: {ticket_id}\ntitle: Export CSV\ntype: feature\nstatus: {status}\n{extra}---\n\n"
            + body(**sections))
    return write_ticket(f"{ticket_id}-export-csv.md", text=text)


def check(run, ticket_id="F-0001") -> dict:
    result = run(SCRIPT, "check", ticket_id)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def status_of(path) -> str:
    return parse_frontmatter(path.read_text())["status"]


# --- check ----------------------------------------------------------------------------


def test_check_complete_ticket(write_ticket, run):
    a = write(write_ticket, **COMPLETE)

    assert check(run) == {
        "id": "F-0001",
        "title": "Export CSV",
        "type": "feature",
        "status": "clarifying",
        "path": str(a),
        "acceptance_criteria": 2,
        "open_questions": 0,
        "missing": [],
    }


def test_check_empty_template(write_ticket, run):
    write(write_ticket, status="idea", questions=COMPLETE["questions"])

    assert check(run)["missing"] == [
        "`## Problem` is empty",
        "`## Proposed behaviour` is empty",
        "`## Acceptance criteria` has no list items",
    ]


def test_html_comments_and_whitespace_do_not_count(write_ticket, run):
    write(write_ticket, **{**COMPLETE, "problem": "<!-- TODO -->\n\n   \n"})

    assert check(run)["missing"] == ["`## Problem` is empty"]


def test_missing_sections_count_as_empty(write_ticket, run):
    write_ticket("F-0001-a.md", text="---\nid: F-0001\ntitle: a\ntype: feature\nstatus: idea\n---\n\nfree text\n")

    assert check(run)["missing"] == [
        "`## Problem` is empty",
        "`## Proposed behaviour` is empty",
        "`## Acceptance criteria` has no list items",
    ]


def test_american_spelling_and_heading_case_are_accepted(write_ticket, run):
    write(write_ticket, **COMPLETE, behaviour_heading="proposed behavior")

    assert check(run)["missing"] == []


def test_acceptance_criteria_need_list_items(write_ticket, run):
    write(write_ticket, **{**COMPLETE, "criteria": "It works well."})

    result = check(run)

    assert result["acceptance_criteria"] == 0
    assert result["missing"] == ["`## Acceptance criteria` has no list items"]


@pytest.mark.parametrize("criteria", ["- a\n- b", "* a\n* b", "1. a\n2. b", "- [ ] a\n- [x] b", "- a\n  - nested\n- b"])
def test_acceptance_criteria_list_syntaxes(write_ticket, run, criteria):
    write(write_ticket, **{**COMPLETE, "criteria": criteria})

    assert check(run)["acceptance_criteria"] == 2


@pytest.mark.parametrize(("questions", "count"), [("- sync or async?\n- which formats?", 2), ("Sync or async?", 1)])
def test_open_questions_block_ready(write_ticket, run, questions, count):
    write(write_ticket, **{**COMPLETE, "questions": questions})

    result = check(run)

    assert result["open_questions"] == count
    assert result["missing"] == [f"`## Open questions` lists {count} open question(s)"]


@pytest.mark.parametrize("status", ["ready", "ready_but_blocked", "in_progress", "done", "deprecated"])
def test_check_reports_tickets_that_cannot_be_refined(write_ticket, run, status):
    write(write_ticket, status=status, **COMPLETE)

    assert check(run)["missing"] == [f"status is `{status}`: only `idea` and `clarifying` tickets can be refined"]


def test_check_unknown_id(write_ticket, run):
    result = run(SCRIPT, "check", "F-0099")

    assert result.returncode == 2
    assert "F-0099 not found" in result.stderr


# --- start ----------------------------------------------------------------------------


def test_start_moves_idea_to_clarifying(write_ticket, run):
    a = write(write_ticket, status="idea")
    text = a.read_text()

    result = run(SCRIPT, "start", "F-0001")

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [f"status: F-0001 idea -> clarifying ({a})"]
    assert a.read_text() == text.replace("status: idea", "status: clarifying", 1)


def test_start_keeps_clarifying(write_ticket, run):
    a = write(write_ticket, status="clarifying")
    before = a.read_bytes()

    result = run(SCRIPT, "start", "F-0001")

    assert result.returncode == 0
    assert result.stdout.splitlines() == [f"unchanged: F-0001 is already clarifying ({a})"]
    assert a.read_bytes() == before


@pytest.mark.parametrize("status", ["ready", "ready_but_blocked", "in_progress", "done", "deprecated"])
def test_start_refuses_other_statuses(write_ticket, run, status):
    a = write(write_ticket, status=status)
    before = a.read_bytes()

    result = run(SCRIPT, "start", "F-0001")

    assert result.returncode == 1
    assert f"F-0001 is {status}: only `idea` and `clarifying` tickets can be refined" in result.stderr
    assert a.read_bytes() == before


# --- ready -----------------------------------------------------------------------------


@pytest.mark.parametrize("status", ["idea", "clarifying"])
def test_ready_when_the_gate_passes(write_ticket, run, status):
    a = write(write_ticket, status=status, **COMPLETE)
    text = a.read_text()

    result = run(SCRIPT, "ready", "F-0001")

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [f"status: F-0001 {status} -> ready ({a})"]
    assert a.read_text() == text.replace(f"status: {status}", "status: ready", 1)


def test_ready_but_blocked_when_a_blocker_is_open(write_ticket, run):
    a = write(write_ticket, extra="blocked_by: [Q-0001]\n", **COMPLETE)
    write_ticket("Q-0001-q.md", id="Q-0001", title="q", type="question", status="clarifying")
    write_ticket("T-0001-t.md", id="T-0001", title="t", type="technical", status="in_progress", blocks=["F-0001"])

    result = run(SCRIPT, "ready", "F-0001")

    assert result.returncode == 0, result.stderr
    assert status_of(a) == "ready_but_blocked"
    assert result.stdout.splitlines() == [f"status: F-0001 clarifying -> ready_but_blocked, by Q-0001, T-0001 ({a})"]


def test_ready_with_closed_blockers(write_ticket, run):
    a = write(write_ticket, extra="blocked_by: [Q-0001]\n", **COMPLETE)
    write_ticket("Q-0001-q.md", id="Q-0001", title="q", type="question", status="done")

    run(SCRIPT, "ready", "F-0001")

    assert status_of(a) == "ready"


def test_ready_refused_when_the_gate_fails(write_ticket, run):
    a = write(write_ticket, **{**COMPLETE, "criteria": "", "questions": "- sync or async?"})
    before = a.read_bytes()

    result = run(SCRIPT, "ready", "F-0001")

    assert result.returncode == 1
    assert result.stderr.splitlines() == [
        "error: F-0001 isn't ready:",
        "  - `## Acceptance criteria` has no list items",
        "  - `## Open questions` lists 1 open question(s)",
    ]
    assert a.read_bytes() == before


@pytest.mark.parametrize("status", ["ready", "ready_but_blocked", "in_progress", "done", "deprecated"])
def test_ready_refuses_other_statuses(write_ticket, run, status):
    a = write(write_ticket, status=status, **COMPLETE)
    before = a.read_bytes()

    result = run(SCRIPT, "ready", "F-0001")

    assert result.returncode == 1
    assert f"status is `{status}`: only `idea` and `clarifying` tickets can be refined" in result.stderr
    assert a.read_bytes() == before


def test_missing_tickets_directory(run, product):
    (product / "tickets").rmdir()

    result = run(SCRIPT, "check", "F-0001")

    assert result.returncode == 2
    assert "tickets directory not found" in result.stderr


# --- list (F-0020) -------------------------------------------------------------------


def test_f0020_3_list_shows_the_tickets_that_need_refinement_in_the_status_order(write_ticket, run, make_run):
    write_ticket("F-0001-a.md", id="F-0001", title="a", type="feature", status="idea",
                 created_at="2026-01-01T00:00:00+00:00")
    write_ticket("F-0002-b.md", id="F-0002", title="b", type="feature", status="clarifying",
                 created_at="2026-01-02T00:00:00+00:00", blocks=["F-0003"])
    write_ticket("F-0003-c.md", id="F-0003", title="c", type="feature", status="ready_but_blocked",
                 blocked_by=["F-0002"])
    write_ticket("F-0004-d.md", id="F-0004", title="d", type="feature", status="ready")

    result = run(SCRIPT, "list")

    assert result.returncode == 0, result.stderr
    listed = json.loads(result.stdout)
    assert [(e["id"], e["status"]) for e in listed] == [("F-0002", "clarifying"), ("F-0001", "idea")]
    status_script = Path(__file__).resolve().parents[2] / "skills" / "pm-status" / "scripts"
    status = json.loads(make_run(status_script)("status.py").stdout)
    assert listed == status["needs_refinement"]
