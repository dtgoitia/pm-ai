"""status.py: report the tickets that are ready, in progress and blocked.

Tickets are grouped by their `status` field as written (`ready`,
`in_progress`, `ready_but_blocked`); every other status is left out. Ready
tickets are listed in the order /dev-implement picks them; the other groups by ID.
Blocked tickets list their open blockers. The script never writes files.
"""

import json

import pytest

SCRIPT = "status.py"


def report(run, *args) -> dict:
    result = run(SCRIPT, *args)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def ids(entries: list[dict]) -> list[str]:
    return [e["id"] for e in entries]


def ticket(write_ticket, ticket_id, status="ready", **fields):
    ticket_type = {"F": "feature", "T": "technical", "Q": "question"}[ticket_id[0]]
    return write_ticket(f"{ticket_id}-x.md", id=ticket_id, title=f"title {ticket_id}", type=ticket_type,
                      status=status, **fields)


# --- grouping ---------------------------------------------------------------------


def test_empty_product(run):
    assert report(run) == {"ready": [], "in_progress": [], "blocked": [], "to_debug": [], "needs_refinement": [],
                           "pm_runs": []}


def test_groups_tickets_by_status(write_ticket, run):
    for i, status in enumerate(["idea", "clarifying", "ready", "ready_but_blocked", "in_progress",
                                "done", "deprecated"], start=1):
        ticket(write_ticket, f"F-{i:04d}", status=status)

    result = report(run)

    assert ids(result["ready"]) == ["F-0003"]
    assert ids(result["blocked"]) == ["F-0004"]
    assert ids(result["in_progress"]) == ["F-0005"]


def test_entries_describe_the_ticket(write_ticket, run):
    a = ticket(write_ticket, "F-0001", blocks=["F-0002"])
    b = ticket(write_ticket, "F-0002", status="ready_but_blocked")
    c = ticket(write_ticket, "T-0001", status="in_progress")

    result = report(run)

    assert result["ready"] == [
        {"id": "F-0001", "title": "title F-0001", "type": "feature", "path": str(a), "unblocks": ["F-0002"]}
    ]
    assert result["blocked"] == [
        {"id": "F-0002", "title": "title F-0002", "type": "feature", "path": str(b),
         "open_blockers": [{"id": "F-0001", "title": "title F-0001", "type": "feature", "status": "ready"}]}
    ]
    assert result["in_progress"] == [
        {"id": "T-0001", "title": "title T-0001", "type": "technical", "path": str(c)}
    ]


def test_questions_are_included(write_ticket, run):
    ticket(write_ticket, "Q-0001")
    ticket(write_ticket, "Q-0002", status="ready_but_blocked", blocked_by=["Q-0001"])

    result = report(run)

    assert ids(result["ready"]) == ["Q-0001"]
    assert ids(result["blocked"]) == ["Q-0002"]


def test_tickets_without_id_are_skipped(write_ticket, run):
    write_ticket("notes.md", title="no id", status="ready")

    assert report(run)["ready"] == []


# --- statuses are trusted -----------------------------------------------------------


def test_stale_ready_ticket_stays_ready(write_ticket, run):
    ticket(write_ticket, "F-0001", status="idea")
    ticket(write_ticket, "F-0002", blocked_by=["F-0001"])

    result = report(run)

    assert ids(result["ready"]) == ["F-0002"]
    assert result["blocked"] == []


def test_stale_blocked_ticket_stays_blocked_with_no_open_blockers(write_ticket, run):
    ticket(write_ticket, "F-0001", status="done")
    ticket(write_ticket, "F-0002", status="ready_but_blocked", blocked_by=["F-0001"])

    blocked = report(run)["blocked"]

    assert ids(blocked) == ["F-0002"]
    assert blocked[0]["open_blockers"] == []


def test_unknown_blockers_are_reported_as_open(write_ticket, run):
    ticket(write_ticket, "F-0001", status="ready_but_blocked", blocked_by=["F-0099"])

    assert report(run)["blocked"][0]["open_blockers"] == [
        {"id": "F-0099", "title": None, "type": None, "status": None}
    ]


# --- ordering -----------------------------------------------------------------------


def test_ready_tickets_are_ordered_like_dev_implement(write_ticket, run):
    ticket(write_ticket, "F-0001", created_at="2026-03-01T00:00:00+00:00")
    ticket(write_ticket, "F-0002")
    ticket(write_ticket, "F-0003", created_at="2026-01-01T00:00:00+00:00")
    ticket(write_ticket, "F-0004", blocks=["F-0005"], created_at="2026-05-01T00:00:00+00:00")
    ticket(write_ticket, "F-0005", status="idea")

    assert ids(report(run)["ready"]) == ["F-0004", "F-0003", "F-0001", "F-0002"]


def test_other_groups_are_ordered_by_id(write_ticket, run):
    for ticket_id in ["F-0003", "T-0001", "F-0001"]:
        ticket(write_ticket, ticket_id, status="in_progress")
    for ticket_id in ["Q-0002", "F-0002"]:
        ticket(write_ticket, ticket_id, status="ready_but_blocked")

    result = report(run)

    assert ids(result["in_progress"]) == ["F-0001", "F-0003", "T-0001"]
    assert ids(result["blocked"]) == ["F-0002", "Q-0002"]


# --- read-only and errors -------------------------------------------------------------


@pytest.mark.parametrize("status", ["ready", "ready_but_blocked"])
def test_never_writes_files(write_ticket, run, status):
    ticket(write_ticket, "F-0001", status="done")
    path = ticket(write_ticket, "F-0002", status=status, blocked_by=["F-0001"] if status != "ready" else ["F-0099"])
    before = path.read_text()

    report(run)

    assert path.read_text() == before


def test_missing_tickets_directory(run, product):
    (product / "tickets").rmdir()

    result = run(SCRIPT)

    assert result.returncode == 2
    assert "tickets directory not found" in result.stderr


# --- needs refinement (F-0020) -------------------------------------------------------


def test_f0020_1_needs_refinement_lists_every_idea_and_clarifying_ticket(write_ticket, run):
    ticket(write_ticket, "F-0001", status="idea")
    ticket(write_ticket, "T-0001", status="clarifying")
    ticket(write_ticket, "Q-0001", status="clarifying")
    ticket(write_ticket, "F-0002", status="ready")
    ticket(write_ticket, "F-0003", status="done")

    entries = report(run)["needs_refinement"]

    assert sorted(ids(entries)) == ["F-0001", "Q-0001", "T-0001"]
    entry = next(e for e in entries if e["id"] == "F-0001")
    assert {k: entry[k] for k in ("id", "title", "type", "status")} == {
        "id": "F-0001", "title": "title F-0001", "type": "feature", "status": "idea"}


def test_f0020_2_needs_refinement_is_in_pick_order_with_what_each_unblocks(write_ticket, run):
    ticket(write_ticket, "F-0001", status="idea", created_at="2026-01-01T00:00:00+00:00")
    ticket(write_ticket, "F-0002", status="clarifying", created_at="2026-01-02T00:00:00+00:00", blocks=["F-0003"])
    ticket(write_ticket, "F-0003", status="ready_but_blocked", created_at="2026-01-03T00:00:00+00:00")

    entries = report(run)["needs_refinement"]

    assert ids(entries) == ["F-0002", "F-0001"]
    assert [e["unblocks"] for e in entries] == [["F-0003"], []]


# --- bugs (F-0023-8) ---------------------------------------------------------------
# /pm-status lists `reported` bugs in a section of their own, in the PDR-0004 order,
# and lists `debugging` bugs under In progress.


def bug(write_ticket, ticket_id, status="reported", **fields):
    return write_ticket(f"{ticket_id}-x.md", id=ticket_id, title=f"title {ticket_id}", type="bug", status=status,
                        **fields)


def test_F_0023_8_reported_bugs_are_to_debug(write_ticket, run):
    path = bug(write_ticket, "B-0001", created_at="2026-01-01T00:00:00+00:00")

    result = report(run)

    assert result["to_debug"] == [
        {"id": "B-0001", "title": "title B-0001", "type": "bug", "path": str(path), "unblocks": []}
    ]
    assert result["ready"] == result["in_progress"] == result["blocked"] == result["needs_refinement"] == []


def test_F_0023_8_to_debug_in_pick_order(write_ticket, run):
    bug(write_ticket, "B-0001", created_at="2026-03-01T00:00:00+00:00")
    bug(write_ticket, "B-0002", created_at="2026-01-01T00:00:00+00:00")
    bug(write_ticket, "B-0003", created_at="2026-05-01T00:00:00+00:00", blocks=["F-0001"])
    ticket(write_ticket, "F-0001", status="ready_but_blocked", blocked_by=["B-0003"])

    assert ids(report(run)["to_debug"]) == ["B-0003", "B-0002", "B-0001"]


def test_F_0023_8_debugging_bugs_are_in_progress(write_ticket, run):
    ticket(write_ticket, "F-0001", status="in_progress")
    bug(write_ticket, "B-0001", status="debugging")

    result = report(run)

    assert ids(result["in_progress"]) == ["B-0001", "F-0001"]
    assert result["to_debug"] == []


def test_F_0023_8_understood_bugs_are_left_out(write_ticket, run):
    bug(write_ticket, "B-0001", status="understood")

    result = report(run)

    assert all(entries == [] for entries in result.values())


def test_F_0023_8_skill_shows_to_debug():
    skill = __import__("pathlib").Path(__file__).resolve().parents[2] / "skills" / "pm-status" / "SKILL.md"
    text = skill.read_text(encoding="utf-8")

    assert "**To debug**" in text
    assert "/dev-debug" in text


# --- PM runs (F-0025) -------------------------------------------------------------


def test_F_0025_4_lists_every_pm_run_with_its_ticket_skill_and_path(tmp_path, product, write_ticket, run):
    import subprocess
    import sys
    from pathlib import Path

    pm_run = Path(__file__).resolve().parents[2] / "scripts" / "pm_run.py"
    repo = product.parent
    ticket(write_ticket, "F-0001", "clarifying")
    for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"], ["config", "user.name", "T"],
                 ["add", "-A"], ["commit", "-q", "-m", "base"]):
        subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
    for args in (["open", "refine", "F-0001"], ["open", "capture"]):
        subprocess.run([sys.executable, str(pm_run), *args], check=True, capture_output=True, cwd=repo)

    runs = report(run)["pm_runs"]

    assert [(r["ticket"], r["skill"], r["worktree"]) for r in runs] == [
        ("F-0001", "refine", str(repo / ".worktrees" / "pm-refine-1")),
        (None, "capture", str(repo / ".worktrees" / "pm-capture-2")),
    ]
