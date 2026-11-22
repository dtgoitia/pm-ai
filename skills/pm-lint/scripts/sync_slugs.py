#!/usr/bin/env python3
"""Rename ticket and decision files so their slug matches their frontmatter title.

The expected file name is `<id>-<slugify(title)>.md`; the title is the source
of truth. Files are skipped (with a warning on stderr) when they lack an `id`
or `title`, when the file-name ID disagrees with the frontmatter ID, or when
the target name already exists. Use --dry-run to preview.
"""

import argparse
import sys
from pathlib import Path

from _tickets import load_decisions, load_tickets, slugify


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    parser.add_argument("--dry-run", action="store_true", help="only print planned renames")
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not (product_dir / "tickets").is_dir():
        print(f"error: tickets directory not found: {(product_dir / 'tickets').resolve()}", file=sys.stderr)
        return 2

    skipped = renamed = 0
    for ticket in [*load_tickets(product_dir), *load_decisions(product_dir)]:
        if not ticket.id or not ticket.title:
            print(f"skip {ticket.path}: missing `id` or `title` in frontmatter", file=sys.stderr)
            skipped += 1
            continue
        if ticket.file_id and ticket.file_id != ticket.id:
            print(f"skip {ticket.path}: file name ID {ticket.file_id} != frontmatter ID {ticket.id}", file=sys.stderr)
            skipped += 1
            continue
        slug = slugify(ticket.title)
        target = ticket.path.with_name(f"{ticket.id}-{slug}.md" if slug else f"{ticket.id}.md")
        if target == ticket.path:
            continue
        if target.exists():
            print(f"skip {ticket.path}: target {target.name} already exists", file=sys.stderr)
            skipped += 1
            continue
        print(f"{'would rename' if args.dry_run else 'renamed'}: {ticket.path} -> {target.name}")
        if not args.dry_run:
            ticket.path.rename(target)
        renamed += 1

    if not renamed and not skipped:
        print("all file names match their titles")
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main())
