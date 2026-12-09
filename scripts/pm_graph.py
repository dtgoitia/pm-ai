"""The blocking graph between tickets, and the order in which /dev-implement picks them.

A blocker is declared either on the blocked ticket (`blocked_by`) or on the
blocker (`blocks`); both sides count. A ticket is open unless it is `done` or
`deprecated`; unknown IDs count as open (dangling references are /pm-lint's
concern, as are duplicate IDs: the first file wins here).
"""

from collections import defaultdict
from datetime import datetime

from pm_tickets import Ticket
from sync_ready_status import CLOSED, blockers_of

# Statuses of the tickets that still need refinement before they can be implemented.
REFINABLE = ("idea", "clarifying")


def created_key(ticket: Ticket) -> tuple[int, float]:
    try:
        return 0, datetime.fromisoformat(ticket.created_at or "").timestamp()
    except ValueError:
        return 1, 0.0  # missing or unparsable: after every dated ticket


class Graph:
    def __init__(self, tickets: list[Ticket]):
        self.by_id: dict[str, Ticket] = {}
        for ticket in tickets:
            if ticket.id:
                self.by_id.setdefault(ticket.id, ticket)
        self.blockers = blockers_of(tickets)
        self.dependents: dict[str, set[str]] = defaultdict(set)
        for ticket_id, ticket_blockers in self.blockers.items():
            for blocker in ticket_blockers:
                self.dependents[blocker].add(ticket_id)

    def is_open(self, ticket_id: str) -> bool:
        ticket = self.by_id.get(ticket_id)
        return ticket is None or ticket.status not in CLOSED

    def open_blockers(self, ticket_id: str) -> list[str]:
        return sorted(b for b in self.blockers[ticket_id] if self.is_open(b))

    def unblocks(self, ticket_id: str) -> list[str]:
        """Open tickets that depend on `ticket_id`, directly or transitively."""
        seen: set[str] = set()
        stack = [ticket_id]
        while stack:
            for dependent in self.dependents[stack.pop()]:
                if dependent != ticket_id and dependent not in seen and self.is_open(dependent):
                    seen.add(dependent)
                    stack.append(dependent)
        return sorted(seen)

    def describe(self, ticket_id: str) -> dict:
        ticket = self.by_id.get(ticket_id)
        return {"id": ticket_id, "title": ticket and ticket.title, "type": ticket and ticket.type,
                "status": ticket and ticket.status}

    def rank_key(self, ticket: Ticket) -> tuple:
        """Most open work unblocked first, then the oldest `created_at`, then the lowest ID."""
        return -len(self.unblocks(ticket.id)), created_key(ticket), ticket.id

    def needs_refinement(self) -> list[Ticket]:
        """`idea` and `clarifying` tickets of any type, in the order ready tickets are picked for development."""
        return sorted((t for t in self.by_id.values() if t.status in REFINABLE), key=self.rank_key)
