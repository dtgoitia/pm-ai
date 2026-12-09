"""pm_graph: the blocking graph between tickets, and the order /dev-implement picks in.

Blockers are declared on either side (`blocked_by` / `blocks`). A ticket is
open unless it is done or deprecated; unknown IDs count as open. Tickets are
ranked by how much open work they unblock (transitively), then oldest
`created_at`, then lowest ID.
"""

from pm_graph import Graph
from pm_tickets import load_tickets


def graph(product) -> Graph:
    return Graph(load_tickets(product))


def ticket(write_ticket, ticket_id, status="ready", **fields):
    return write_ticket(f"{ticket_id}-x.md", id=ticket_id, title=f"title {ticket_id}", type="feature",
                      status=status, **fields)


def ranked_ids(product) -> list[str]:
    g = graph(product)
    return [i.id for i in sorted(g.by_id.values(), key=g.rank_key)]


def test_blockers_count_from_both_sides(write_ticket, product):
    ticket(write_ticket, "F-0001", blocks=["F-0003"])
    ticket(write_ticket, "F-0002")
    ticket(write_ticket, "F-0003", blocked_by=["F-0002"])

    g = graph(product)

    assert g.blockers["F-0003"] == {"F-0001", "F-0002"}
    assert g.dependents["F-0001"] == {"F-0003"}


def test_open_blockers_skip_closed_and_keep_unknown(write_ticket, product):
    ticket(write_ticket, "F-0001", status="done")
    ticket(write_ticket, "F-0002", status="deprecated")
    ticket(write_ticket, "F-0003", status="idea")
    ticket(write_ticket, "F-0004", blocked_by=["F-0001", "F-0002", "F-0003", "F-0099"])

    assert graph(product).open_blockers("F-0004") == ["F-0003", "F-0099"]


def test_unblocks_is_transitive_open_and_cycle_safe(write_ticket, product):
    ticket(write_ticket, "F-0001", blocks=["F-0002"], blocked_by=["F-0004"])
    ticket(write_ticket, "F-0002", blocks=["F-0003", "F-0005"])
    ticket(write_ticket, "F-0003", blocks=["F-0004"])
    ticket(write_ticket, "F-0004")
    ticket(write_ticket, "F-0005", status="done")

    assert graph(product).unblocks("F-0001") == ["F-0002", "F-0003", "F-0004"]


def test_duplicate_ids_keep_the_first_file(write_ticket, product):
    write_ticket("F-0001-a.md", id="F-0001", title="first", status="ready")
    write_ticket("F-0001-b.md", id="F-0001", title="second", status="ready")

    assert graph(product).by_id["F-0001"].title == "first"


def test_rank_most_unblocking_then_oldest_then_lowest_id(write_ticket, product):
    ticket(write_ticket, "F-0001", created_at="2026-03-01T00:00:00+00:00")
    ticket(write_ticket, "F-0002")  # no created_at: after dated tickets
    ticket(write_ticket, "F-0003", created_at="2026-01-01T00:00:00+00:00")
    ticket(write_ticket, "F-0004", blocks=["F-0005"], created_at="2026-05-01T00:00:00+00:00")
    ticket(write_ticket, "F-0005", status="idea", created_at="2026-01-01T00:00:00+00:00")
    ticket(write_ticket, "F-0006")

    assert ranked_ids(product) == ["F-0004", "F-0003", "F-0005", "F-0001", "F-0002", "F-0006"]


def test_f0020_2_needs_refinement_lists_idea_and_clarifying_tickets_in_pick_order(write_ticket, product):
    ticket(write_ticket, "F-0001", status="idea", created_at="2026-01-02T00:00:00+00:00")
    ticket(write_ticket, "F-0002", status="clarifying", created_at="2026-01-01T00:00:00+00:00")
    ticket(write_ticket, "F-0003", status="idea", created_at="2026-01-03T00:00:00+00:00", blocks=["F-0004"])
    ticket(write_ticket, "F-0004", status="ready_but_blocked")
    ticket(write_ticket, "F-0005", status="ready")
    write_ticket("Q-0001-x.md", id="Q-0001", title="q", type="question", status="clarifying",
                 created_at="2026-01-04T00:00:00+00:00")

    assert [i.id for i in graph(product).needs_refinement()] == ["F-0003", "F-0002", "F-0001", "Q-0001"]
