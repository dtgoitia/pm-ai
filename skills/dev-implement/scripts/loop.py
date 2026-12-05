#!/usr/bin/env python3
"""The deterministic part of /dev-implement: decide and apply the implementation loop's next step (PDR-0010).

  next <ID>     read the implementation ticket in the ticket's latest worktree and say
                what comes next, applying the transitions /dev-implement owns:
                  - an in-between status a step left behind (implementation_designed,
                    tasked_up, coded) moves on to the next step's status
                  - implementation_verified: "No errors found" resets the
                    implementation-verification count and moves to verifying_product;
                    errors count one more failure and move back to tasking_up
                  - product_verified: "No errors found" means complete and merge;
                    errors count one more failure and move back to designing_implementation
                  - a verification failing 3 times in a row stops the loop instead
  resume <ID>   reset both failure counts (the user has stepped in), then as next

Prints JSON: `action` (run, complete or stop), the `skill` to run, the
`status`, the `worktree` (run every step there) and, for stop, the `reason`.
Run it from the main working tree. Every change is committed on the
development branch.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_implementations import (  # noqa: E402
    JUDGED_HEADING,
    NO_ERRORS,
    Refused,
    commit_on_development_branch,
    move,
    read_status,
    section,
)
from pm_tickets import parse_frontmatter, set_field  # noqa: E402
from worktree import Context  # noqa: E402

MAX_FAILURES = 3
STEPS = {
    "designing_implementation": "/dev-design",
    "tasking_up": "/dev-task-up",
    "coding": "/dev-code",
    "verifying_implementation": "/dev-verify-implementation",
    "verifying_product": "/dev-verify-product",
}
IN_BETWEEN = {"implementation_designed": "tasking_up", "tasked_up": "coding", "coded": "verifying_implementation"}
VERIFICATIONS = {
    "implementation_verified": ("Implementation verification notes", "implementation_verification_failures",
                                "tasking_up", "implementation verification"),
    "product_verified": ("Product verification notes", "product_verification_failures",
                         "designing_implementation", "product verification"),
}
COUNT_FIELDS = ("implementation_verification_failures", "product_verification_failures")


def count(path: Path, name: str) -> int:
    value = parse_frontmatter(path.read_text(encoding="utf-8")).get(name)
    return int(value) if isinstance(value, str) and value.isdigit() else 0


def passed(notes: str) -> bool:
    return notes.partition(JUDGED_HEADING)[0].strip() == NO_ERRORS


def step(ticket_id: str, path: Path, worktree: Path) -> dict:
    status = read_status(path)
    if status in IN_BETWEEN:
        move(path, status, IN_BETWEEN[status])
        status = IN_BETWEEN[status]
    if status in VERIFICATIONS:
        notes_name, field, back_to, label = VERIFICATIONS[status]
        notes = section(path.read_text(encoding="utf-8"), notes_name)
        if not notes:
            return {"action": "stop", "status": status, "worktree": str(worktree), "skill": None,
                    "reason": f"the {notes_name} hold no outcome: run the {label} again"}
        if passed(notes):
            if status == "product_verified":
                return {"action": "complete", "status": status, "worktree": str(worktree), "skill": "/pm-complete"}
            set_field(path, field, "0")
            move(path, status, "verifying_product")
            status = "verifying_product"
        else:
            failures = count(path, field) + 1
            set_field(path, field, str(failures))
            if failures >= MAX_FAILURES:
                commit_on_development_branch(path, f"{ticket_id}: {label} failed {failures} times in a row")
                return {"action": "stop", "status": status, "worktree": str(worktree), "skill": None,
                        "reason": f"the {label} failed {failures} times in a row; see the {notes_name}. "
                                  f"Resume with /dev-implement {ticket_id} once you've stepped in"}
            move(path, status, back_to)
            status = back_to
    if status not in STEPS:
        raise Refused(f"{ticket_id}'s implementation ticket has an unknown status: {status}")
    return {"action": "run", "status": status, "worktree": str(worktree), "skill": STEPS[status]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("next", help="decide and apply the next step").add_argument("id")
    commands.add_parser("resume", help="reset the failure counts, then decide the next step").add_argument("id")
    args = parser.parse_args()

    try:
        ctx = Context(Path(args.product_dir), args.id)
        worktree, _ = ctx.latest()
        path = ctx.product_dir(worktree) / "implementations" / f"{args.id}.md"
        if not path.is_file():
            raise Refused(f"no implementation ticket for {args.id} in {worktree}", code=2)
        if args.command == "resume":
            for name in COUNT_FIELDS:
                set_field(path, name, "0")
            commit_on_development_branch(path, f"{args.id}: resume, failure counts reset")
        print(json.dumps(step(args.id, path, worktree), indent=2))
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
