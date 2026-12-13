#!/usr/bin/env python3
"""Print the next available ticket ID for a given ticket type.

IDs have the format X-nnnn, where X is the type prefix (F=feature,
T=technical, Q=question, B=bug) and nnnn is a zero-padded counter that is
independent per prefix. Every file under the product directory is scanned,
matching IDs both in file names and in frontmatter `id:` fields, so the
result never collides with an existing ticket.
"""

import argparse
import sys
from pathlib import Path

# Shared helpers live in the repo's top-level scripts/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_common import slugify, used_numbers  # noqa: E402

PREFIXES = {"feature": "F", "technical": "T", "question": "Q", "bug": "B"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("type", choices=sorted(PREFIXES), help="ticket type")
    parser.add_argument("--title", help="also print the ticket file name for this title")
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not product_dir.is_dir():
        print(f"error: product directory not found: {product_dir.resolve()} (run /pm-init first)", file=sys.stderr)
        return 1

    prefix = PREFIXES[args.type]
    numbers = used_numbers(product_dir, prefix)
    ticket_id = f"{prefix}-{max(numbers, default=0) + 1:04d}"
    print(ticket_id)
    if args.title is not None:
        slug = slugify(args.title)
        print(f"{ticket_id}-{slug}.md" if slug else f"{ticket_id}.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
