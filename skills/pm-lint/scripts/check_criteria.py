#!/usr/bin/env python3
"""Check the acceptance criterion IDs of feature and technical tickets.

Each criterion is written `- [ ] <ticket ID>-<n>: <criterion>` (PDR-0008).
Reports on stderr (exit code 1 if anything is found):
  - missing ID: a criterion without an ID, in a ticket past refinement
    (`idea` and `clarifying` tickets may still have unnumbered criteria)
  - duplicate ID: the same ID used more than once in a ticket
  - wrong prefix: an ID whose prefix isn't the ticket's own ID
Question tickets aren't checked. Problems are sorted by ticket ID.
"""

import argparse
import sys
from collections import Counter
from pathlib import Path

from _tickets import load_tickets

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_criteria import NUMBERED_TYPES, find_criteria  # noqa: E402
from pm_graph import REFINABLE  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not (product_dir / "tickets").is_dir():
        print(f"error: tickets directory not found: {(product_dir / 'tickets').resolve()}", file=sys.stderr)
        return 2

    problems: list[tuple[str, str]] = []
    for ticket in load_tickets(product_dir):
        if not ticket.id or ticket.type not in NUMBERED_TYPES:
            continue
        try:
            lines = ticket.path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        criteria = find_criteria(lines)
        for criterion in criteria:
            if criterion.id is None:
                if ticket.status in REFINABLE:
                    continue
                problems.append((ticket.id, (f"missing ID: {ticket.id} has a criterion without an ID: "
                                            f"\"{criterion.text}\" ({ticket.path})")))
            elif criterion.prefix != ticket.id:
                problems.append((ticket.id, (f"wrong prefix: {criterion.id} in {ticket.id} has another ticket's "
                                            f"prefix ({ticket.path})")))
        counts = Counter(c.id for c in criteria if c.id and c.prefix == ticket.id)
        for criterion_id, count in counts.items():
            if count > 1:
                problems.append((ticket.id, (f"duplicate ID: {criterion_id} is used {count} times in {ticket.id} "
                                            f"({ticket.path})")))

    for _, problem in sorted(problems, key=lambda p: p[0]):
        print(problem, file=sys.stderr)
    if not problems:
        print("no acceptance criterion problems found")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
