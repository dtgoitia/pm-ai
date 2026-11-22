#!/usr/bin/env python3
"""Report ticket and decision files that share the same ID.

Tickets (product/tickets/) and decisions (product/decisions/) are both scanned.
A file's ID is taken from its frontmatter `id:` field, falling back to the
ID in its file name. Duplicates are reported on stderr; the exit code is 1
if any are found, 0 otherwise.
"""

import argparse
import sys
from collections import defaultdict
from pathlib import Path

from _tickets import load_decisions, load_tickets


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not (product_dir / "tickets").is_dir():
        print(f"error: tickets directory not found: {(product_dir / 'tickets').resolve()}", file=sys.stderr)
        return 2

    by_id: dict[str, list[Path]] = defaultdict(list)
    for ticket in [*load_tickets(product_dir), *load_decisions(product_dir)]:
        ticket_id = ticket.id or ticket.file_id
        if ticket_id:
            by_id[ticket_id].append(ticket.path)

    duplicates = {i: paths for i, paths in sorted(by_id.items()) if len(paths) > 1}
    for ticket_id, paths in duplicates.items():
        print(f"duplicate ID {ticket_id}:", file=sys.stderr)
        for path in paths:
            print(f"  {path}", file=sys.stderr)

    if not duplicates:
        print("no duplicate IDs found")
    return 1 if duplicates else 0


if __name__ == "__main__":
    sys.exit(main())
