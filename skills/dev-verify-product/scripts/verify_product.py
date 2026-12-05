#!/usr/bin/env python3
"""The deterministic part of /dev-verify-product: run the checks per acceptance criterion and record the outcome.

  start <ID>         clear the Product verification notes, so only this run's
                     outcome can be recorded (PDR-0009), and print JSON: the
                     product ticket's acceptance criteria and the checks
  run-checks <ID>    run every check command in the repository root; print JSON
                     with a verdict per criterion: met (all its checks exit 0),
                     unmet (one fails), judge (not deterministically checkable)
                     or uncovered (neither checked nor marked)
  write-notes <ID>   replace the Product verification notes with stdin: one
                     `- <criterion ID>: …` item per unmet criterion, or exactly
                     "No errors found", then a "Judged rather than checked:" list
                     naming every criterion that isn't deterministically checkable
  finish <ID>        verifying_product -> product_verified, once the notes hold an outcome

<ID> is the product ticket's ID. Every command refuses (exit 1) unless the
implementation ticket is at `verifying_product`; a missing ticket exits 2.
Only the Product verification notes and the status are ever changed.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_criteria import find_criteria  # noqa: E402
from pm_implementations import (  # noqa: E402
    Refused,
    checks,
    implementation_path,
    move,
    product_notes_problem,
    replace_section,
    repo_root,
    require_status,
    run_check,
    section,
)
from pm_tickets import load_tickets  # noqa: E402

STATUS = "verifying_product"
NOTES = "Product verification notes"


def criteria(product_dir: Path, ticket_id: str) -> list[dict]:
    ticket = next((t for t in load_tickets(product_dir) if t.id == ticket_id), None)
    if ticket is None:
        raise Refused(f"product ticket {ticket_id} not found", code=2)
    return [{"id": c.id, "text": c.text} for c in find_criteria(ticket.path.read_text(encoding="utf-8").splitlines())
            if c.id]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("start", "clear the notes and report the criteria and checks"),
                            ("run-checks", "run every check and give a verdict per criterion"),
                            ("write-notes", "replace the notes with stdin"),
                            ("finish", "move verifying_product -> product_verified")]:
        commands.add_parser(name, help=help_text).add_argument("id", help="the product ticket's ID")
    args = parser.parse_args()
    product_dir, ticket_id = Path(args.product_dir), args.id

    try:
        path = implementation_path(product_dir, ticket_id)
        require_status(path, ticket_id, STATUS)
        text = path.read_text(encoding="utf-8")
        found = checks(section(text, "Proposed implementation"))
        judged = [c.criterion for c in found if c.command is None]
        if args.command == "start":
            report = {
                "product_ticket": ticket_id,
                "implementation": str(path),
                "criteria": criteria(product_dir, ticket_id),
                "checks": [{"criterion": c.criterion, "command": c.command, "reason": c.reason} for c in found],
            }
            path.write_text(replace_section(text, NOTES, ""), encoding="utf-8")
            print(json.dumps(report, indent=2))
        elif args.command == "run-checks":
            repo = repo_root(product_dir)
            exit_codes: dict[str, int] = {}
            for check in found:
                if check.command is not None and check.command not in exit_codes:
                    print(f"$ {check.command}", file=sys.stderr)
                    exit_codes[check.command] = run_check(repo, check.command)
            verdicts = []
            for criterion in criteria(product_dir, ticket_id):
                mine = [c for c in found if c.criterion == criterion["id"]]
                failed = [c.command for c in mine if c.command is not None and exit_codes[c.command] != 0]
                if not mine:
                    verdict = "uncovered"
                elif failed:
                    verdict = "unmet"
                elif all(c.command is None for c in mine):
                    verdict = "judge"
                else:
                    verdict = "met"
                verdicts.append({**criterion, "verdict": verdict, "failed_checks": failed})
            print(json.dumps({"criteria": verdicts}, indent=2))
        elif args.command == "write-notes":
            notes = sys.stdin.read()
            if problem := product_notes_problem(notes, judged):
                raise Refused(problem)
            path.write_text(replace_section(text, NOTES, notes.strip()), encoding="utf-8")
            print(f"written: {NOTES} of {ticket_id} ({path})")
        else:
            if problem := product_notes_problem(section(text, NOTES), judged):
                raise Refused(f"no valid outcome recorded yet: {problem}")
            move(path, STATUS, "product_verified")
            print(f"status: {ticket_id} {STATUS} -> product_verified")
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
