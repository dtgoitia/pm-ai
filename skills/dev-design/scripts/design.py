#!/usr/bin/env python3
"""The deterministic part of /dev-design: read, write and hand over an implementation ticket's design.

  check <ID>     print JSON: the product ticket's acceptance criteria, the
                 current Proposed implementation and the product verification notes
  write <ID>     replace the Proposed implementation with stdin, if its
                 `### Checks` cover every acceptance criterion and it has no tasks
  finish <ID>    designing_implementation -> implementation_designed -> tasking_up
  unclear <ID>   add the questions on stdin (one per line) to the product
                 ticket's Open questions, move it from in_progress back to
                 clarifying, and delete the implementation ticket

<ID> is the product ticket's ID. Every command refuses (exit 1) unless the
implementation ticket is at `designing_implementation`; a missing ticket exits 2.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_criteria import find_criteria  # noqa: E402
from pm_implementations import (  # noqa: E402
    Refused,
    append_to_section,
    coverage_problems,
    implementation_path,
    move,
    replace_section,
    require_status,
    section,
)
from pm_tickets import Ticket, load_tickets, set_field  # noqa: E402

STATUS = "designing_implementation"
TASK_LIKE_RE = re.compile(r"^\s*[-*+] \[[ xX]\]", re.MULTILINE)


def product_ticket(product_dir: Path, ticket_id: str) -> Ticket:
    ticket = next((t for t in load_tickets(product_dir) if t.id == ticket_id), None)
    if ticket is None:
        raise Refused(f"product ticket {ticket_id} not found", code=2)
    return ticket


def criteria(ticket: Ticket) -> list[dict]:
    lines = ticket.path.read_text(encoding="utf-8").splitlines()
    return [{"id": c.id, "text": c.text} for c in find_criteria(lines)]


def validate(proposal: str, ticket: Ticket) -> None:
    problems = coverage_problems(proposal, [c["id"] for c in criteria(ticket) if c["id"]])
    if TASK_LIKE_RE.search(proposal):
        problems.append("the Proposed implementation contains tasks (checklist items); tasks are /dev-task-up's job")
    if not proposal.strip():
        problems.insert(0, "the Proposed implementation is empty")
    if problems:
        raise Refused("\n".join(["the Proposed implementation isn't complete:", *(f"  - {p}" for p in problems)]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("check", "report the criteria, the current design and the product verification notes"),
                            ("write", "replace the Proposed implementation with stdin"),
                            ("finish", "move designing_implementation -> implementation_designed -> tasking_up"),
                            ("unclear", "send the product ticket back to clarifying with the questions on stdin")]:
        commands.add_parser(name, help=help_text).add_argument("id", help="the product ticket's ID")
    args = parser.parse_args()
    product_dir, ticket_id = Path(args.product_dir), args.id

    try:
        path = implementation_path(product_dir, ticket_id)
        require_status(path, ticket_id, STATUS)
        ticket = product_ticket(product_dir, ticket_id)
        text = path.read_text(encoding="utf-8")
        if args.command == "check":
            notes = section(text, "Product verification notes")
            print(json.dumps({
                "product_ticket": ticket_id,
                "product_ticket_path": str(ticket.path),
                "implementation": str(path),
                "criteria": criteria(ticket),
                "loop_back": bool(notes),
                "product_verification_notes": notes,
                "proposed_implementation": section(text, "Proposed implementation"),
            }, indent=2))
        elif args.command == "write":
            proposal = sys.stdin.read()
            validate(proposal, ticket)
            path.write_text(replace_section(text, "Proposed implementation", proposal), encoding="utf-8")
            print(f"written: Proposed implementation of {ticket_id} ({path})")
        elif args.command == "finish":
            validate(section(text, "Proposed implementation"), ticket)
            move(path, "designing_implementation", "implementation_designed")
            move(path, "implementation_designed", "tasking_up")
            print(f"status: {ticket_id} designing_implementation -> implementation_designed")
            print(f"status: {ticket_id} implementation_designed -> tasking_up")
        else:
            questions = [q.strip() for q in sys.stdin.read().splitlines() if q.strip()]
            if not questions:
                raise Refused("no questions: say what's unclear in the product ticket")
            if ticket.status != "in_progress":
                raise Refused(f"{ticket_id} is {ticket.status}, not in_progress")
            ticket_text = ticket.path.read_text(encoding="utf-8")
            ticket.path.write_text(append_to_section(ticket_text, "Open questions", [f"- {q}" for q in questions]),
                                   encoding="utf-8")
            set_field(ticket.path, "status", "clarifying")
            path.unlink()
            print(f"status: {ticket_id} in_progress -> clarifying ({ticket.path})")
            print(f"deleted: {path}")
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
