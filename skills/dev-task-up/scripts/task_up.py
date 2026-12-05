#!/usr/bin/env python3
"""The deterministic part of /dev-task-up: read, extend and hand over an implementation ticket.

  check <ID>    print JSON: the implementation ticket, its product ticket, its
                tasks and implementation verification notes
  append <ID>   append the tasks given on stdin, one per line, as
                `- [ ] <n>. <task>`, numbered from the highest existing + 1
  finish <ID>   tasking_up -> tasked_up -> coding, once there is an unchecked task

<ID> is the product ticket's ID. Every command refuses (exit 1) unless the
implementation ticket is at `tasking_up`; a missing ticket exits 2. Only the
Tasks section and the status are ever changed.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_implementations import (  # noqa: E402
    Refused,
    append_tasks,
    implementation_path,
    move,
    require_status,
    section,
    tasks,
)
from pm_tickets import load_tickets  # noqa: E402

STATUS = "tasking_up"


def check(product_dir: Path, product_ticket: str, path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    found = tasks(text)
    ticket = next((t for t in load_tickets(product_dir) if t.id == product_ticket), None)
    return {
        "product_ticket": product_ticket,
        "product_ticket_path": str(ticket.path) if ticket else None,
        "implementation": str(path),
        "status": STATUS,
        "loop_back": bool(found),
        "tasks": [{"number": t.number, "done": t.done, "text": t.text} for t in found],
        "next_task_number": max((t.number for t in found), default=0) + 1,
        "implementation_verification_notes": section(text, "Implementation verification notes"),
    }


def append(path: Path) -> list[str]:
    new = sys.stdin.read().splitlines()
    text, numbers = append_tasks(path.read_text(encoding="utf-8"), new)
    path.write_text(text, encoding="utf-8")
    added = [t.strip() for t in new if t.strip()]
    return [f"added: {n}. {t}" for n, t in zip(numbers, added, strict=True)]


def finish(product_ticket: str, path: Path) -> list[str]:
    if not any(not t.done for t in tasks(path.read_text(encoding="utf-8"))):
        raise Refused(f"{product_ticket} has no unchecked task to code; append tasks first")
    move(path, "tasking_up", "tasked_up")
    move(path, "tasked_up", "coding")
    return [f"status: {product_ticket} tasking_up -> tasked_up", f"status: {product_ticket} tasked_up -> coding"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("check", "report the implementation ticket's tasks and notes"),
                            ("append", "append the tasks given on stdin, one per line"),
                            ("finish", "move tasking_up -> tasked_up -> coding")]:
        commands.add_parser(name, help=help_text).add_argument("id", help="the product ticket's ID")
    args = parser.parse_args()
    product_dir = Path(args.product_dir)

    try:
        path = implementation_path(product_dir, args.id)
        require_status(path, args.id, STATUS)
        if args.command == "check":
            print(json.dumps(check(product_dir, args.id, path), indent=2))
        elif args.command == "append":
            print("\n".join(append(path)))
        else:
            print("\n".join(finish(args.id, path)))
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
