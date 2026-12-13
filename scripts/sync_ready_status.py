#!/usr/bin/env python3
"""Switch tickets between `ready` and `ready_but_blocked` based on their blockers.

A ticket is `ready_but_blocked` while at least one of its blockers is neither
`done` nor `deprecated`, and `ready` otherwise. A blocker is declared either
on the blocked ticket (`blocked_by`) or on the blocker (`blocks`); both sides
count. Tickets with any other status are never changed.

Only the `status:` value in the frontmatter is rewritten (quotes and trailing
comments are kept). Changes are printed on stdout, sorted by ticket ID.
"""

import argparse
import sys
from collections import defaultdict
from pathlib import Path

from pm_tickets import Ticket, load_tickets, set_field

READY, BLOCKED = "ready", "ready_but_blocked"
# `understood` is a bug's final status (F-0023).
CLOSED = {"done", "deprecated", "understood"}


def blockers_of(tickets: list[Ticket]) -> dict[str, set[str]]:
    """Map each ticket ID to the IDs of the tickets that block it, from both sides."""
    blockers: dict[str, set[str]] = defaultdict(set)
    for ticket in tickets:
        if not ticket.id:
            continue
        blockers[ticket.id].update(ticket.relations["blocked_by"])
        for blocked in ticket.relations["blocks"]:
            blockers[blocked].add(ticket.id)
    return blockers


def expected_status(ticket: Ticket, blockers: set[str], status_by_id: dict[str, set[str | None]]) -> str:
    # Unknown or duplicated IDs are pm-lint's concern; they count as open here.
    is_open = any(not status_by_id.get(b) or not status_by_id[b] <= CLOSED for b in blockers)
    return BLOCKED if is_open else READY


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    parser.add_argument("--dry-run", action="store_true", help="only print planned changes")
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not (product_dir / "tickets").is_dir():
        print(f"error: tickets directory not found: {(product_dir / 'tickets').resolve()}", file=sys.stderr)
        return 2

    tickets = load_tickets(product_dir)
    blockers = blockers_of(tickets)
    status_by_id: dict[str, set[str | None]] = defaultdict(set)
    for ticket in tickets:
        if ticket.id:
            status_by_id[ticket.id].add(ticket.status)

    changes = []
    for ticket in tickets:
        if not ticket.id or ticket.status not in (READY, BLOCKED):
            continue
        status = expected_status(ticket, blockers[ticket.id], status_by_id)
        if status != ticket.status:
            changes.append((ticket, status))

    for ticket, status in sorted(changes, key=lambda change: (change[0].id, str(change[0].path))):
        print(f"{'would update' if args.dry_run else 'updated'}: {ticket.id} {ticket.status} -> {status} ({ticket.path})")
        if not args.dry_run:
            set_field(ticket.path, "status", status)

    if not changes:
        print("all ready statuses are up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
