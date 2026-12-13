"""next_ticket.py: pick the next unblocked ready ticket and claim it.

Candidates are features and technical tickets whose status is `ready` (or a
stale `ready_but_blocked`) and whose blockers are all done or deprecated.
The one that unblocks the most open work (transitively) wins; ties go to the
oldest `created_at`, then the lowest ID. The pick is claimed by setting
`status: in_progress`.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = "next_ticket.py"
SCRIPT_PATH = Path(__file__).resolve().parents[2] / "skills" / "dev-implement" / "scripts" / SCRIPT


def pick(run, *args) -> dict:
    result = run(SCRIPT, *args)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def picked_id(run, *args) -> str | None:
    picked = pick(run, *args)["picked"]
    return picked and picked["id"]


def status_of(path) -> str:
    return next(line for line in path.read_text().splitlines() if line.startswith("status:"))


def feature(write_ticket, ticket_id, status="ready", **fields):
    return write_ticket(f"{ticket_id}-x.md", id=ticket_id, title=f"title {ticket_id}",
                      type="technical" if ticket_id.startswith("T") else "feature", status=status, **fields)


# --- picking and claiming --------------------------------------------------------


def test_picks_and_claims_the_only_candidate(write_ticket, run):
    text = (
        "---\nid: F-0001\ntitle: Export CSV\ntype: feature\nstatus: ready   # comment\n"
        "created_at: 2026-01-01T00:00:00+00:00\n---\n\n## Problem\n\nstatus: ready\n"
    )
    a = write_ticket("F-0001-export-csv.md", text=text)

    result = pick(run)

    assert result["picked"] == {
        "id": "F-0001",
        "title": "Export CSV",
        "type": "feature",
        "path": str(a),
        "unblocks": [],
        "context": [],
    }
    assert a.read_text() == text.replace("status: ready   #", "status: in_progress   #", 1)


def test_nothing_to_pick(write_ticket, run):
    a = feature(write_ticket, "F-0001", status="in_progress")
    before = a.read_bytes()

    result = pick(run)

    assert result == {"picked": None, "waiting": [], "ready_questions": []}
    assert a.read_bytes() == before


def test_a_claimed_ticket_is_not_picked_again(write_ticket, run):
    feature(write_ticket, "F-0001")

    assert picked_id(run) == "F-0001"
    assert picked_id(run) is None


@pytest.mark.parametrize("status", ["idea", "clarifying", "in_progress", "done", "deprecated"])
def test_only_ready_tickets_are_candidates(write_ticket, run, status):
    feature(write_ticket, "F-0001", status=status)

    assert picked_id(run) is None


def test_technical_tickets_are_candidates(write_ticket, run):
    feature(write_ticket, "T-0001")

    assert picked_id(run) == "T-0001"


def test_dry_run_does_not_claim(write_ticket, run):
    a = feature(write_ticket, "F-0001")
    before = a.read_bytes()

    assert picked_id(run, "--dry-run") == "F-0001"
    assert a.read_bytes() == before


# --- blockers --------------------------------------------------------------------------


def test_ready_ticket_with_open_blocker_is_skipped_and_waiting(write_ticket, run):
    # Stale `ready`: its blocker isn't done, so it must not be picked.
    a = feature(write_ticket, "F-0001", blocked_by=["Q-0001"])
    write_ticket("Q-0001-q.md", id="Q-0001", title="Sync or async?", type="question", status="clarifying")
    before = a.read_bytes()

    result = pick(run)

    assert result["picked"] is None
    assert result["waiting"] == [{
        "id": "F-0001",
        "title": "title F-0001",
        "status": "ready",
        "open_blockers": [{"id": "Q-0001", "title": "Sync or async?", "type": "question", "status": "clarifying"}],
    }]
    assert a.read_bytes() == before


def test_blocker_declared_with_blocks_counts(write_ticket, run):
    feature(write_ticket, "F-0001")
    feature(write_ticket, "F-0002", status="in_progress", blocks=["F-0001"])

    assert picked_id(run) is None


def test_stale_blocked_ticket_with_closed_blockers_is_a_candidate(write_ticket, run):
    feature(write_ticket, "F-0001", status="ready_but_blocked", blocked_by=["F-0002", "F-0003"])
    feature(write_ticket, "F-0002", status="done")
    feature(write_ticket, "F-0003", status="deprecated")

    assert picked_id(run) == "F-0001"


def test_waiting_lists_only_ready_features_and_technical_tickets(write_ticket, run):
    feature(write_ticket, "F-0001", status="ready_but_blocked", blocked_by=["F-0009"])
    feature(write_ticket, "F-0002", status="clarifying", blocked_by=["F-0009"])
    feature(write_ticket, "T-0001", status="ready_but_blocked", blocked_by=["F-0009"])
    feature(write_ticket, "F-0009", status="in_progress")

    assert [w["id"] for w in pick(run)["waiting"]] == ["F-0001", "T-0001"]


# --- questions ---------------------------------------------------------------------------


def test_questions_are_never_picked_but_reported(write_ticket, run):
    q = write_ticket("Q-0001-q.md", id="Q-0001", title="Sync or async?", type="question", status="ready")
    before = q.read_bytes()

    result = pick(run)

    assert result["picked"] is None
    assert result["ready_questions"] == [{"id": "Q-0001", "title": "Sync or async?", "path": str(q)}]
    assert q.read_bytes() == before


def test_blocked_questions_are_not_reported_as_ready(write_ticket, run):
    write_ticket("Q-0001-q.md", id="Q-0001", title="q", type="question", status="ready_but_blocked",
               blocked_by=["F-0001"])
    feature(write_ticket, "F-0001", status="in_progress")

    assert pick(run)["ready_questions"] == []


# --- ordering -------------------------------------------------------------------------------


def test_most_unblocking_ticket_wins(write_ticket, run):
    feature(write_ticket, "F-0001")
    feature(write_ticket, "F-0002", blocks=["F-0003", "F-0004"])
    feature(write_ticket, "F-0003", status="ready_but_blocked")
    feature(write_ticket, "F-0004", status="clarifying")

    result = pick(run)

    assert result["picked"]["id"] == "F-0002"
    assert result["picked"]["unblocks"] == ["F-0003", "F-0004"]


def test_unblocked_work_is_counted_transitively(write_ticket, run):
    # F-0001 blocks 2 tickets directly; F-0002 blocks 1, which blocks 2 more.
    feature(write_ticket, "F-0001", blocks=["F-0011", "F-0012"])
    feature(write_ticket, "F-0011", status="idea")
    feature(write_ticket, "F-0012", status="idea")
    feature(write_ticket, "F-0002", blocks=["F-0021"])
    feature(write_ticket, "F-0021", status="ready_but_blocked", blocks=["F-0022", "F-0023"])
    feature(write_ticket, "F-0022", status="idea")
    feature(write_ticket, "F-0023", status="idea")

    result = pick(run)

    assert result["picked"]["id"] == "F-0002"
    assert result["picked"]["unblocks"] == ["F-0021", "F-0022", "F-0023"]


def test_closed_dependents_do_not_count(write_ticket, run):
    feature(write_ticket, "F-0001", blocks=["F-0011", "F-0012"])
    feature(write_ticket, "F-0011", status="done")
    feature(write_ticket, "F-0012", status="deprecated")
    feature(write_ticket, "F-0002", blocks=["F-0021"])
    feature(write_ticket, "F-0021", status="idea")

    assert picked_id(run) == "F-0002"


def test_dependency_cycles_do_not_loop_forever(write_ticket, run):
    feature(write_ticket, "F-0001", blocks=["F-0002"])
    feature(write_ticket, "F-0002", status="idea", blocks=["F-0003"])
    feature(write_ticket, "F-0003", status="idea", blocks=["F-0002"])

    result = pick(run)

    assert result["picked"]["unblocks"] == ["F-0002", "F-0003"]


def test_ties_go_to_the_oldest_created(write_ticket, run):
    feature(write_ticket, "F-0001", created_at="2026-03-01T00:00:00+00:00")
    feature(write_ticket, "F-0002", created_at="2026-02-01T00:00:00+00:00")

    assert picked_id(run) == "F-0002"


def test_created_timestamps_compare_across_time_zones(write_ticket, run):
    # 10:00+02:00 is 08:00 UTC, earlier than 09:00+00:00.
    feature(write_ticket, "F-0001", created_at="2026-03-01T09:00:00+00:00")
    feature(write_ticket, "F-0002", created_at="2026-03-01T10:00:00+02:00")

    assert picked_id(run) == "F-0002"


def test_tickets_without_created_come_after_dated_ones(write_ticket, run):
    feature(write_ticket, "F-0001")
    feature(write_ticket, "F-0002", created_at="2026-03-01T00:00:00+00:00")

    assert picked_id(run) == "F-0002"


def test_remaining_ties_go_to_the_lowest_id(write_ticket, run):
    feature(write_ticket, "T-0001")
    feature(write_ticket, "F-0002")

    assert picked_id(run) == "F-0002"


# --- context ------------------------------------------------------------------------------------


def test_context_lists_related_tickets_and_their_decisions(write_ticket, write_decision, run, product):
    feature(write_ticket, "F-0001", related_to=["F-0005"], blocked_by=["Q-0001"], supersedes=["F-0006"])
    q = write_ticket("Q-0001-q.md", id="Q-0001", title="q", type="question", status="done", decision="ADR-0001")
    d = write_decision("ADR-0001-x.md", id="ADR-0001", title="x", question="Q-0001")
    related = feature(write_ticket, "F-0005", status="idea")
    superseded = feature(write_ticket, "F-0006", status="deprecated")
    blocker = feature(write_ticket, "F-0007", status="done", blocks=["F-0001"])
    dependent = feature(write_ticket, "F-0008", status="idea", blocked_by=["F-0001"])
    feature(write_ticket, "F-0009", status="idea")  # unrelated

    context = pick(run)["picked"]["context"]

    assert context == sorted(str(p) for p in [q, d, related, superseded, blocker, dependent])


# --- concurrency / errors --------------------------------------------------------------------------


def test_concurrent_runs_never_claim_the_same_ticket(write_ticket, product):
    for n in range(1, 4):
        feature(write_ticket, f"F-000{n}")
    command = [sys.executable, str(SCRIPT_PATH), "--product-dir", str(product)]

    processes = [subprocess.Popen(command, stdout=subprocess.PIPE, text=True) for _ in range(8)]
    picks = [json.loads(p.communicate()[0])["picked"] for p in processes]

    claimed = sorted(p["id"] for p in picks if p)
    assert claimed == ["F-0001", "F-0002", "F-0003"]


def test_missing_tickets_directory(run, product):
    (product / "tickets").rmdir()

    result = run(SCRIPT)

    assert result.returncode == 2
    assert "tickets directory not found" in result.stderr


# --- bugs (F-0023-7: /dev-implement never picks a bug ticket) ------------------


@pytest.mark.parametrize("status", ["ready", "ready_but_blocked", "reported", "debugging"])
def test_F_0023_7_never_picks_a_bug(run, write_ticket, status):
    bug = write_ticket("B-0001-x.md", id="B-0001", title="a bug", type="bug", status=status,
                       created_at="2026-01-01T00:00:00+00:00")
    before = bug.read_text()

    assert picked_id(run) is None
    assert bug.read_text() == before


def test_F_0023_7_picks_the_feature_not_the_older_bug(run, write_ticket):
    write_ticket("B-0001-x.md", id="B-0001", title="a bug", type="bug", status="ready",
                 created_at="2026-01-01T00:00:00+00:00", blocks=["F-0002"])
    feature(write_ticket, "F-0001", created_at="2026-06-01T00:00:00+00:00")

    assert picked_id(run) == "F-0001"
