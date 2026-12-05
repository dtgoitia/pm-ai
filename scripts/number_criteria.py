#!/usr/bin/env python3
"""Give every unnumbered acceptance criterion of a feature or technical ticket an ID.

Usage: number_criteria.py [--product-dir DIR] [ID ...]

Without IDs, every feature and technical ticket is numbered. A criterion
without an ID gets `<ticket ID>-<n>`, with <n> the highest number already in
the ticket + 1; existing IDs never change (PDR-0008). Question tickets are
left unnumbered. Prints `numbered: <ID> (<n> criteria)` for each ticket it
changed.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_criteria import NUMBERED_TYPES, number_criteria  # noqa: E402
from pm_tickets import load_tickets  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    parser.add_argument("ids", nargs="*", metavar="ID", help="tickets to number (default: all)")
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not (product_dir / "tickets").is_dir():
        print(f"error: tickets directory not found: {(product_dir / 'tickets').resolve()}", file=sys.stderr)
        return 2

    tickets = {t.id: t for t in load_tickets(product_dir) if t.id}
    unknown = [i for i in args.ids if i not in tickets]
    if unknown:
        print(f"error: unknown ticket(s): {', '.join(unknown)}", file=sys.stderr)
        return 1

    for ticket_id in args.ids or sorted(tickets):
        ticket = tickets[ticket_id]
        if ticket.type not in NUMBERED_TYPES:
            if args.ids:
                print(f"skipped: {ticket_id} is a {ticket.type or 'ticket without a type'}")
            continue
        text = ticket.path.read_text(encoding="utf-8")
        new_text, count = number_criteria(text, ticket_id)
        if count:
            ticket.path.write_text(new_text, encoding="utf-8")
            print(f"numbered: {ticket_id} ({count} criteria) ({ticket.path})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
