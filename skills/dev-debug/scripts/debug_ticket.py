#!/usr/bin/env python3
"""The deterministic steps of /dev-debug on a bug ticket (F-0023).

  check <ID>     print the bug's status, whether its Findings are written and
                 its fix tickets (related feature or technical tickets) as JSON
  start <ID>     `reported` -> `debugging`; a `debugging` bug is resumed as is
  findings <ID>  replace the body of the bug's `## Findings` section with the
                 text on stdin (the divergence and what causes it); only while
                 the bug is `debugging`
  fix <ID> <feature|technical> --title <title>
                 create the ticket that fixes the bug, the way /pm-capture does
                 (`status: idea`, the text on stdin, if any, as its Problem),
                 linked to the bug with `related_to` on both tickets; only
                 while the bug is `debugging`
  finish <ID>    `debugging` -> `understood`, once the Findings are written and
                 the bug is related to a fix ticket

A bug goes `reported` -> `debugging` -> `understood`. Every subcommand refuses
a ticket that isn't a bug (exit 1) and an unknown ID (exit 2), changing
nothing.
"""

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# Shared helpers live in the repo's top-level scripts/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_tickets import BUG_STATUSES, Ticket, load_tickets, set_field  # noqa: E402
from relate import relate  # noqa: E402

# The fix ticket is captured the way /pm-capture captures tickets: its ID logic and its template.
PM_CAPTURE = Path(__file__).resolve().parents[2] / "pm-capture"

REPORTED, DEBUGGING, UNDERSTOOD = BUG_STATUSES
FIX_TYPES = ("feature", "technical")
FINDINGS = "Findings"


class Refused(Exception):
    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code


def find(tickets: list[Ticket], ticket_id: str) -> Ticket:
    matches = [ticket for ticket in tickets if ticket.id == ticket_id]
    if not matches:
        raise Refused(f"{ticket_id} not found", code=2)
    if len(matches) > 1:
        raise Refused(f"{ticket_id} is used by more than one file; run /pm-lint first", code=2)
    return matches[0]


def find_bug(product_dir: Path, bug_id: str) -> tuple[Ticket, list[Ticket]]:
    tickets = load_tickets(product_dir)
    bug = find(tickets, bug_id)
    if bug.type != "bug":
        raise Refused(f"{bug_id} is not a bug (type: {bug.type})")
    return bug, tickets


def section_bounds(lines: list[str], heading: str) -> tuple[int, int] | None:
    """Indexes of the `## heading` line and of the line that ends its body (next `#`/`##` heading or EOF)."""
    start = next((i for i, line in enumerate(lines) if line.rstrip() == f"## {heading}"), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"^#{1,2} ", lines[i])), len(lines))
    return start, end


def findings_written(path: Path) -> bool:
    lines = path.read_text(encoding="utf-8").splitlines()
    bounds = section_bounds(lines, FINDINGS)
    if bounds is None:
        return False
    body = "\n".join(lines[bounds[0] + 1:bounds[1]])
    return bool(re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL).strip())


def fix_tickets(bug: Ticket, tickets: list[Ticket]) -> list[Ticket]:
    """Feature and technical tickets related to the bug, from either side."""
    return sorted((t for t in tickets if t.id and t.type in FIX_TYPES
                   and (t.id in bug.relations["related_to"] or bug.id in t.relations["related_to"])),
                  key=lambda t: t.id)


def check(product_dir: Path, bug_id: str) -> dict:
    bug, tickets = find_bug(product_dir, bug_id)
    return {
        "id": bug.id,
        "title": bug.title,
        "status": bug.status,
        "path": str(bug.path),
        "findings_written": findings_written(bug.path),
        "fix_tickets": [{"id": t.id, "title": t.title, "type": t.type, "path": str(t.path)}
                        for t in fix_tickets(bug, tickets)],
    }


def start(product_dir: Path, bug_id: str) -> str:
    bug, _ = find_bug(product_dir, bug_id)
    if bug.status == DEBUGGING:
        return f"resumed: {bug_id} is already {DEBUGGING} ({bug.path})"
    if bug.status != REPORTED:
        raise Refused(f"{bug_id} is {bug.status}: only a {REPORTED} or {DEBUGGING} bug can be debugged")
    set_field(bug.path, "status", DEBUGGING)
    return f"status: {bug_id} {REPORTED} -> {DEBUGGING} ({bug.path})"


def write_findings(product_dir: Path, bug_id: str, text: str) -> str:
    bug, _ = find_bug(product_dir, bug_id)
    if bug.status != DEBUGGING:
        raise Refused(f"{bug_id} is {bug.status}: findings are written while the bug is {DEBUGGING}")
    text = text.strip()
    if not text:
        raise Refused("the findings are empty: pass the divergence and its cause on stdin")
    lines = bug.path.read_text(encoding="utf-8").splitlines(keepends=True)
    bounds = section_bounds([line.rstrip("\r\n") for line in lines], FINDINGS)
    body = ["\n", *(line + "\n" for line in text.splitlines()), "\n"]
    if bounds is None:  # no section yet: add it at the end
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        lines += ["\n", f"## {FINDINGS}\n", *body[:-1]]
    else:
        start, end = bounds
        lines[start + 1:end] = body if end < len(lines) else body[:-1]
    bug.path.write_text("".join(lines), encoding="utf-8")
    return f"findings: written in {bug_id} ({bug.path})"


def load_next_id():
    spec = importlib.util.spec_from_file_location("pm_capture_next_id", PM_CAPTURE / "scripts" / "next_id.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def create_fix(product_dir: Path, bug_id: str, kind: str, title: str, problem: str) -> list[str]:
    bug, _ = find_bug(product_dir, bug_id)
    if kind not in FIX_TYPES:
        raise Refused(f"a fix ticket is a feature or a technical ticket, not a {kind}")
    if bug.status != DEBUGGING:
        raise Refused(f"{bug_id} is {bug.status}: the fix ticket is created while the bug is {DEBUGGING}")
    if not title.strip():
        raise Refused("the fix ticket needs a title")

    next_id = load_next_id()
    prefix = next_id.PREFIXES[kind]
    fix_id = f"{prefix}-{max(next_id.used_numbers(product_dir, prefix), default=0) + 1:04d}"
    slug = next_id.slugify(title)
    path = product_dir / "tickets" / (f"{fix_id}-{slug}.md" if slug else f"{fix_id}.md")

    text = (PM_CAPTURE / "templates" / "ticket.md").read_text(encoding="utf-8")
    created = datetime.now().astimezone().isoformat(timespec="seconds")
    for placeholder, value in (("<ID>", fix_id), ("<TITLE>", title), ("<TYPE>", kind), ("<CREATED>", created)):
        text = text.replace(placeholder, value, 1)
    if problem.strip():
        text = text.replace("## Problem\n", f"## Problem\n\n{problem.strip()}\n", 1)
    path.write_text(text, encoding="utf-8")

    return [f"created: {fix_id} ({path})", *relate(product_dir, "add", bug_id, "related_to", fix_id)]


def finish(product_dir: Path, bug_id: str) -> str:
    bug, tickets = find_bug(product_dir, bug_id)
    if bug.status != DEBUGGING:
        raise Refused(f"{bug_id} is {bug.status}: only a {DEBUGGING} bug can be finished")
    missing = []
    if not findings_written(bug.path):
        missing.append(f"its {FINDINGS} section is empty (run `findings`)")
    if not fix_tickets(bug, tickets):
        missing.append("it isn't related to a feature or technical fix ticket (run `fix`)")
    if missing:
        raise Refused(f"{bug_id} isn't understood yet: " + "; ".join(missing))
    set_field(bug.path, "status", UNDERSTOOD)
    return f"status: {bug_id} {DEBUGGING} -> {UNDERSTOOD} ({bug.path})"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "start", "findings", "finish"):
        commands.add_parser(name).add_argument("id", metavar="ID")
    fix = commands.add_parser("fix")
    fix.add_argument("id", metavar="ID")
    fix.add_argument("type", choices=FIX_TYPES)
    fix.add_argument("--title", required=True)
    args = parser.parse_args()

    product_dir = Path(args.product_dir)
    if not (product_dir / "tickets").is_dir():
        print(f"error: tickets directory not found: {(product_dir / 'tickets').resolve()}", file=sys.stderr)
        return 2
    try:
        if args.command == "check":
            print(json.dumps(check(product_dir, args.id), indent=2))
        elif args.command == "start":
            print(start(product_dir, args.id))
        elif args.command == "finish":
            print(finish(product_dir, args.id))
        elif args.command == "findings":
            print(write_findings(product_dir, args.id, sys.stdin.read()))
        else:
            for line in create_fix(product_dir, args.id, args.type, args.title, sys.stdin.read()):
                print(line)
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
