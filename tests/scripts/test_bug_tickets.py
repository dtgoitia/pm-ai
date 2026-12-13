"""Shared ticket code recognises bug tickets (`B-nnnn`) and their statuses.

Criterion F-0023-10: /pm-lint accepts the `B` prefix and the bug statuses.
"""

from pathlib import Path

from pm_graph import Graph
from pm_tickets import load_tickets
from sync_ready_status import CLOSED


def test_F_0023_10_bug_id_from_file_name(write_ticket, product: Path):
    write_ticket("B-0001-crash.md", id="B-0001", title="Crash", type="bug", status="reported")

    [ticket] = load_tickets(product)

    assert ticket.file_id == "B-0001"


def test_F_0023_10_bug_ids_in_relations(write_ticket, product: Path):
    write_ticket("F-0001-fix.md", id="F-0001", type="feature", status="idea", related_to=["B-0001"])

    [ticket] = load_tickets(product)

    assert ticket.relations["related_to"] == ["B-0001"]


def test_F_0023_10_bug_statuses():
    from pm_tickets import BUG_STATUSES

    assert BUG_STATUSES == ("reported", "debugging", "understood")


def test_F_0023_10_understood_bug_is_closed(write_ticket, product: Path):
    write_ticket("B-0001-crash.md", id="B-0001", type="bug", status="understood", blocks=["F-0001"])
    write_ticket("F-0001-fix.md", id="F-0001", type="feature", status="ready_but_blocked", blocked_by=["B-0001"])

    graph = Graph(load_tickets(product))

    assert "understood" in CLOSED
    assert graph.open_blockers("F-0001") == []
