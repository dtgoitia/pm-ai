#!/usr/bin/env python3
"""The deterministic part of /dev-verify-implementation: gather, run the checks, record the outcome, hand over.

  start <ID> [--base B]   clear the Implementation verification notes, so only this
                          run's outcome can be recorded (PDR-0009), and print JSON:
                          the Proposed implementation, its checks, the tasks, and the
                          files changed since the branch left B (default: the
                          branch checked out in the main working tree),
                          uncommitted changes included
  run-checks <ID>         run every check command in the repository root; print
                          JSON: each one's exit code, the failed and the
                          not-checkable criteria
  write-notes <ID>        replace the Implementation verification notes with stdin:
                          one `- ` item per error, or exactly "No errors found"
  finish <ID>             verifying_implementation -> implementation_verified, once
                          the notes hold an outcome

<ID> is the product ticket's ID. Every command refuses (exit 1) unless the
implementation ticket is at `verifying_implementation`; a missing ticket exits 2.
Only the Implementation verification notes and the status are ever changed.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_implementations import (  # noqa: E402
    Refused,
    checks,
    git,
    implementation_path,
    main_branch,
    move,
    notes_problem,
    replace_section,
    repo_root,
    require_status,
    run_check,
    section,
    tasks,
)

STATUS = "verifying_implementation"
NOTES = "Implementation verification notes"


def changed_files(repo: Path, base: str) -> list[dict]:
    merge_base = git(repo, "merge-base", base, "HEAD").stdout.strip()
    changed = []
    for line in git(repo, "diff", "--name-status", merge_base).stdout.splitlines():
        status, _, path = line.partition("\t")
        changed.append({"status": status, "path": path.split("\t")[-1]})
    for path in git(repo, "ls-files", "--others", "--exclude-standard").stdout.splitlines():
        changed.append({"status": "??", "path": path})
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start", help="clear the notes and report what to verify")
    start.add_argument("id")
    start.add_argument("--base", help="the branch the implementation left (default: the branch checked out in the "
                                     "main working tree)")
    for name, help_text in [("run-checks", "run every check and report the exit codes"),
                            ("write-notes", "replace the notes with stdin"),
                            ("finish", "move verifying_implementation -> implementation_verified")]:
        commands.add_parser(name, help=help_text).add_argument("id")
    args = parser.parse_args()
    product_dir, ticket_id = Path(args.product_dir), args.id

    try:
        path = implementation_path(product_dir, ticket_id)
        require_status(path, ticket_id, STATUS)
        text = path.read_text(encoding="utf-8")
        proposal = section(text, "Proposed implementation")
        if args.command == "start":
            base = args.base or main_branch(repo_root(product_dir))
            report = {
                "product_ticket": ticket_id,
                "implementation": str(path),
                "proposed_implementation": proposal,
                "checks": [{"criterion": c.criterion, "command": c.command, "reason": c.reason}
                           for c in checks(proposal)],
                "tasks": [{"number": t.number, "done": t.done, "text": t.text} for t in tasks(text)],
                "base": base,
                "changed_files": changed_files(repo_root(product_dir), base),
            }
            path.write_text(replace_section(text, NOTES, ""), encoding="utf-8")
            print(json.dumps(report, indent=2))
        elif args.command == "run-checks":
            repo = repo_root(product_dir)
            results = []
            for check in checks(proposal):
                if check.command is not None:
                    print(f"$ {check.command}", file=sys.stderr)
                    code = run_check(repo, check.command)
                    results.append({"criterion": check.criterion, "command": check.command, "exit_code": code,
                                    "passed": code == 0})
            print(json.dumps({
                "results": results,
                "failed": [r["criterion"] for r in results if not r["passed"]],
                "not_checkable": [c.criterion for c in checks(proposal) if c.command is None],
            }, indent=2))
        elif args.command == "write-notes":
            notes = sys.stdin.read()
            if problem := notes_problem(notes):
                raise Refused(problem)
            path.write_text(replace_section(text, NOTES, notes.strip()), encoding="utf-8")
            print(f"written: {NOTES} of {ticket_id} ({path})")
        else:
            if problem := notes_problem(section(text, NOTES)):
                raise Refused(f"no outcome recorded yet: {problem}")
            move(path, STATUS, "implementation_verified")
            print(f"status: {ticket_id} {STATUS} -> implementation_verified")
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
