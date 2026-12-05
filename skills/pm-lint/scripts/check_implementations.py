#!/usr/bin/env python3
"""Check the implementation tickets in product/implementations/.

An implementation ticket is named after the product ticket it implements
(`<product ticket ID>.md`, ADR-0006). Reports on stderr (exit code 1 if
anything is found):
  - missing product ticket: no `product_ticket` field
  - name mismatch: `product_ticket` doesn't match the file name
  - unknown ID: `product_ticket` names a ticket that doesn't exist
  - invalid status: `status` isn't one of the implementation loop's statuses
  - invalid count: a verification failure count isn't a non-negative integer
Problems are sorted by file name.
"""

import argparse
import re
import sys
from pathlib import Path

from _tickets import (
    FAILURE_COUNT_FIELDS,
    IMPLEMENTATION_STATUSES,
    load_implementations,
    load_tickets,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not (product_dir / "tickets").is_dir():
        print(f"error: tickets directory not found: {(product_dir / 'tickets').resolve()}", file=sys.stderr)
        return 2

    ticket_ids = {ticket.id for ticket in load_tickets(product_dir) if ticket.id}
    problems: list[str] = []
    for implementation in load_implementations(product_dir):  # sorted by file name
        path, name = implementation.path, implementation.path.name
        product_ticket = implementation.product_ticket
        if not product_ticket:
            problems.append(f"missing product ticket: {name} has no `product_ticket` field ({path})")
        elif name != f"{product_ticket}.md":
            problems.append(f"name mismatch: {name} implements {product_ticket}, "
                            f"but should be named {product_ticket}.md ({path})")
        elif product_ticket not in ticket_ids:
            problems.append(f"unknown ID: {name} implements {product_ticket}, which doesn't exist ({path})")
        if implementation.status not in IMPLEMENTATION_STATUSES:
            problems.append(f"invalid status: {name} has status {implementation.status or '(none)'}, "
                            f"which isn't a status of the implementation loop ({path})")
        for field in FAILURE_COUNT_FIELDS:
            value = implementation.failure_counts[field]
            if value is None or not re.fullmatch(r"\d+", value):
                problems.append(f"invalid count: {name} has {field} {value or '(none)'}, "
                                f"which isn't a non-negative integer ({path})")

    for problem in problems:
        print(problem, file=sys.stderr)
    if not problems:
        print("no implementation ticket problems found")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
