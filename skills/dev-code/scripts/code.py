#!/usr/bin/env python3
"""The deterministic part of /dev-code: carry out an implementation ticket's tasks, tests first, one commit each.

  check <ID>                             print JSON: the next task to code (the first
                                         unchecked one), every task, and the checks
  commit-tests <ID> <n> --check <cmd>    the task's tests must fail (<cmd> exits 1, the
                                         failing-tests exit code); commit them as
                                         `<ID>-T<n>: tests: <task>`. Any other non-zero
                                         exit code means the tests didn't run (e.g. pytest:
                                         2 collection or import error, 4 usage error,
                                         5 no tests selected), and is refused
  commit-code <ID> <n> [--check <cmd>]   the tests must pass (<cmd> exits 0); check task <n>
                                         off and commit as `<ID>-T<n>: <task>`
  finish <ID>                            coding -> coded -> verifying_implementation,
                                         once every task is checked

<ID> is the product ticket's ID, and <n> must be the first unchecked task.
Every command refuses (exit 1) unless the implementation ticket is at
`coding`; a missing ticket exits 2. Commands run with a shell in the root of
the git repository holding the product directory, where commits are made.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from pm_implementations import (  # noqa: E402
    Refused,
    Task,
    check_task,
    checks,
    git,
    implementation_path,
    move,
    repo_root,
    require_status,
    run_check,
    section,
    tasks,
)

STATUS = "coding"
TESTS_FAILED = 1  # the exit code of test runners (pytest, unittest, ...) when tests ran and some failed


def next_task(found: list[Task]) -> Task | None:
    return next((t for t in sorted(found, key=lambda t: t.number) if not t.done), None)


def require_next(product_ticket: str, path: Path, number: int) -> Task:
    task = next_task(tasks(path.read_text(encoding="utf-8")))
    if task is None:
        raise Refused(f"{product_ticket} has no unchecked task left; run finish")
    if task.number != number:
        raise Refused(f"task {task.number} comes first: tasks are coded in order")
    return task


def commit(repo: Path, message: str, exclude: Path | None = None) -> str:
    git(repo, "add", "-A")
    if exclude is not None:  # unstage it, whether it's tracked or new
        subprocess.run(["git", "-C", str(repo), "reset", "-q", "--", str(exclude)], check=False, capture_output=True)
    if subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet"], check=False).returncode == 0:
        raise Refused("nothing to commit")
    git(repo, "commit", "-q", "-m", message)
    return git(repo, "rev-parse", "--short", "HEAD").stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="report the next task to code").add_argument("id")
    tests = commands.add_parser("commit-tests", help="commit the task's failing tests")
    tests.add_argument("id")
    tests.add_argument("task", type=int)
    tests.add_argument("--check", required=True, help="command running the task's tests; must fail")
    code = commands.add_parser("commit-code", help="check the task off and commit its implementation")
    code.add_argument("id")
    code.add_argument("task", type=int)
    code.add_argument("--check", help="command running the task's tests; must pass")
    commands.add_parser("finish", help="move coding -> coded -> verifying_implementation").add_argument("id")
    args = parser.parse_args()
    product_dir, ticket_id = Path(args.product_dir), args.id

    try:
        path = implementation_path(product_dir, ticket_id)
        require_status(path, ticket_id, STATUS)
        text = path.read_text(encoding="utf-8")
        if args.command == "check":
            found = tasks(text)
            task = next_task(found)
            print(json.dumps({
                "product_ticket": ticket_id,
                "implementation": str(path),
                "next_task": {"number": task.number, "id": f"{ticket_id}-T{task.number}", "text": task.text}
                if task else None,
                "tasks": [{"number": t.number, "done": t.done, "text": t.text} for t in found],
                "checks": [{"criterion": c.criterion, "command": c.command, "reason": c.reason}
                           for c in checks(section(text, "Proposed implementation"))],
            }, indent=2))
        elif args.command == "commit-tests":
            task = require_next(ticket_id, path, args.task)
            repo = repo_root(product_dir)
            code = run_check(repo, args.check)
            if code == 0:
                raise Refused(f"the tests of {ticket_id}-T{task.number} already pass (`{args.check}` exited 0): "
                              "they must fail before the implementation is written")
            if code != TESTS_FAILED:
                raise Refused(f"the tests of {ticket_id}-T{task.number} didn't run (`{args.check}` exited {code}, "
                              f"not {TESTS_FAILED}): fix the test setup (imports, collection, the command) so they "
                              "fail for the right reason")
            sha = commit(repo, f"{ticket_id}-T{task.number}: tests: {task.text}", exclude=path.resolve())
            print(f"committed: {sha} {ticket_id}-T{task.number}: tests: {task.text}")
        elif args.command == "commit-code":
            task = require_next(ticket_id, path, args.task)
            repo = repo_root(product_dir)
            if args.check and run_check(repo, args.check) != 0:
                raise Refused(f"the tests of {ticket_id}-T{task.number} fail (`{args.check}`): keep coding")
            path.write_text(check_task(text, task.number), encoding="utf-8")
            try:
                sha = commit(repo, f"{ticket_id}-T{task.number}: {task.text}")
            except Refused:
                path.write_text(text, encoding="utf-8")
                raise
            print(f"committed: {sha} {ticket_id}-T{task.number}: {task.text}")
        else:
            task = next_task(tasks(text))
            if task is not None:
                raise Refused(f"task {task.number} isn't done: every task must be checked first")
            move(path, "coding", "coded")
            move(path, "coded", "verifying_implementation")
            print(f"status: {ticket_id} coding -> coded")
            print(f"status: {ticket_id} coded -> verifying_implementation")
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
