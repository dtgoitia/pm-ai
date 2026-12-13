#!/usr/bin/env python3
"""Report the product tickets that are ready, in progress, blocked and that need refinement, and the PM runs.

Tickets are grouped by their `status` field as written; tickets with any other
status (done, deprecated) are left out, as are files with no `id`. The script never writes files: stale `ready` / `ready_but_blocked`
statuses are /pm-lint's concern.

Prints JSON:
  ready        `ready` tickets, in the order /dev-implement picks them (most open work
               unblocked first, then oldest `created_at`, then lowest ID), with
               `unblocks`: the open tickets they unblock, directly or transitively
  in_progress  `in_progress` tickets and `debugging` bugs, by ID
  blocked      `ready_but_blocked` tickets, by ID, with `open_blockers`
               (id, title, type, status; unknown IDs have null fields)
  to_debug     `reported` bugs, in the same order as `ready` and with `unblocks`:
               the first one is the next to investigate with /dev-debug
  needs_refinement
               `idea` and `clarifying` tickets of any type, with their
               `status`, in the same order as `ready` and with `unblocks`
  pm_runs      every PM worktree (F-0025), oldest first: `ticket` (null until
               known), `skill`, `worktree`, `branch` and `created_at`; each is
               a run going on in another session or one that was interrupted
"""

import argparse
import json
import sys
from pathlib import Path

# Shared helpers live in the repo's top-level scripts/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_graph import Graph  # noqa: E402
from pm_implementations import Refused  # noqa: E402
from pm_run import runs  # noqa: E402
from pm_tickets import BUG_STATUSES, Ticket, load_tickets  # noqa: E402
from sync_ready_status import BLOCKED, READY  # noqa: E402

IN_PROGRESS = "in_progress"
REPORTED, DEBUGGING, _ = BUG_STATUSES


def entry(ticket: Ticket, **extra) -> dict:
    return {"id": ticket.id, "title": ticket.title, "type": ticket.type, "path": str(ticket.path), **extra}


def status_report(product_dir: Path) -> dict:
    graph = Graph(load_tickets(product_dir))

    def with_status(*statuses: str) -> list[Ticket]:
        return sorted((i for i in graph.by_id.values() if i.status in statuses), key=lambda i: i.id)

    return {
        "ready": [entry(i, unblocks=graph.unblocks(i.id))
                  for i in sorted(with_status(READY), key=graph.rank_key)],
        "in_progress": [entry(i) for i in with_status(IN_PROGRESS, DEBUGGING)],
        "blocked": [entry(i, open_blockers=[graph.describe(b) for b in graph.open_blockers(i.id)])
                    for i in with_status(BLOCKED)],
        "to_debug": [entry(i, unblocks=graph.unblocks(i.id))
                     for i in sorted(with_status(REPORTED), key=graph.rank_key)],
        "needs_refinement": [entry(i, status=i.status, unblocks=graph.unblocks(i.id))
                             for i in graph.needs_refinement()],
        "pm_runs": pm_runs(product_dir),
    }


def pm_runs(product_dir: Path) -> list[dict]:
    try:
        return runs(product_dir.resolve())
    except Refused:  # not in a git repository: no worktrees
        return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not (product_dir / "tickets").is_dir():
        print(f"error: tickets directory not found: {(product_dir / 'tickets').resolve()}", file=sys.stderr)
        return 2

    print(json.dumps(status_report(product_dir), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
