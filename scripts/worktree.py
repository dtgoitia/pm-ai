#!/usr/bin/env python3
"""One git worktree and development branch per implementation attempt (PDR-0012).

  start <ID>       commit the product ticket's in_progress claim on the main
                   branch, create the worktree .worktrees/<ID>-<n>/ on a new
                   branch dev/<ID>-<n> (<n>: one more than the highest attempt),
                   list .worktrees/ in .git/info/exclude, and create the
                   implementation ticket there at designing_implementation
  path <ID>        print the latest worktree of the ticket
  integrate <ID>   merge the main branch into the development branch and run
                   every check of the Proposed implementation again; refuses on
                   a merge conflict (aborted) or a failing check
  merge <ID>       once the product ticket is done in the worktree: delete the
                   implementation ticket, squash the branch into one commit on
                   the main branch, then remove the worktree and the branch
  send-back <ID>   commit the product ticket's return to clarifying (from the
                   worktree) on the main branch; the worktree and branch are kept

Run it from the main working tree, which must have the main branch checked
out. Refusals (exit 1) never delete a worktree or a branch: kept ones are
left for the user to inspect and clean up.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_implementations import Refused, checks, git, run_check, section  # noqa: E402
from pm_tickets import Ticket, load_tickets  # noqa: E402

TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "implementation.md"
WORKTREES = ".worktrees"


class Context:
    def __init__(self, product_dir: Path, ticket_id: str):
        self.ticket_id = ticket_id
        self.repo = Path(git(product_dir, "rev-parse", "--show-toplevel").stdout.strip())
        main = git(self.repo, "worktree", "list", "--porcelain").stdout.splitlines()[0]
        self.main = Path(main.removeprefix("worktree "))
        if self.repo.resolve() != self.main.resolve():
            raise Refused(f"run it from the main working tree ({self.main}), not from a worktree")
        self.product_rel = product_dir.resolve().relative_to(self.repo.resolve())
        self.main_branch = git(self.main, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()

    def product_dir(self, root: Path) -> Path:
        return root / self.product_rel

    def ticket(self, root: Path) -> Ticket:
        ticket = next((t for t in load_tickets(self.product_dir(root)) if t.id == self.ticket_id), None)
        if ticket is None:
            raise Refused(f"{self.ticket_id} not found in {self.product_dir(root)}", code=2)
        return ticket

    def attempts(self) -> list[int]:
        pattern = re.compile(rf"^dev/{re.escape(self.ticket_id)}-(\d+)$")
        branches = git(self.main, "branch", "--list", f"dev/{self.ticket_id}-*", "--format=%(refname:short)").stdout
        numbers = {int(m.group(1)) for b in branches.split() if (m := pattern.match(b))}
        root = self.main / WORKTREES
        if root.is_dir():
            numbers |= {int(p.name.rsplit("-", 1)[1]) for p in root.glob(f"{self.ticket_id}-*")
                        if p.name.rsplit("-", 1)[1].isdigit()}
        return sorted(numbers)

    def latest(self) -> tuple[Path, str]:
        for n in reversed(self.attempts()):
            path = self.main / WORKTREES / f"{self.ticket_id}-{n}"
            if path.is_dir():
                return path, f"dev/{self.ticket_id}-{n}"
        raise Refused(f"{self.ticket_id} has no worktree; run start", code=2)


def staged(repo: Path) -> bool:
    return subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--quiet"], check=False).returncode != 0


def exclude_worktrees(main: Path) -> None:
    exclude = Path(git(main, "rev-parse", "--git-common-dir").stdout.strip())
    exclude = (exclude if exclude.is_absolute() else main / exclude) / "info" / "exclude"
    lines = exclude.read_text(encoding="utf-8").splitlines() if exclude.exists() else []
    if f"{WORKTREES}/" not in lines:
        exclude.parent.mkdir(parents=True, exist_ok=True)
        exclude.write_text("\n".join([*lines, f"{WORKTREES}/"]) + "\n", encoding="utf-8")


def start(ctx: Context) -> dict:
    ticket = ctx.ticket(ctx.main)
    if ticket.status != "in_progress":
        raise Refused(f"{ctx.ticket_id} is {ticket.status}, not in_progress: claim it first")
    git(ctx.main, "add", "--", str(ticket.path))
    if staged(ctx.main):
        git(ctx.main, "commit", "-q", "-m", f"{ctx.ticket_id}: claim", "--", str(ticket.path))
    exclude_worktrees(ctx.main)
    n = max(ctx.attempts(), default=0) + 1
    worktree, branch = ctx.main / WORKTREES / f"{ctx.ticket_id}-{n}", f"dev/{ctx.ticket_id}-{n}"
    git(ctx.main, "worktree", "add", "-q", "-b", branch, str(worktree), ctx.main_branch)
    implementation = ctx.product_dir(worktree) / "implementations" / f"{ctx.ticket_id}.md"
    implementation.parent.mkdir(parents=True, exist_ok=True)
    implementation.write_text(TEMPLATE.read_text(encoding="utf-8").replace("<PRODUCT_TICKET_ID>", ctx.ticket_id),
                              encoding="utf-8")
    git(worktree, "add", "-A")
    git(worktree, "commit", "-q", "-m", f"{ctx.ticket_id}: start implementation")
    return {"product_ticket": ctx.ticket_id, "worktree": str(worktree), "branch": branch, "attempt": n,
            "main_branch": ctx.main_branch, "implementation": str(implementation)}


def integrate(ctx: Context) -> dict:
    worktree, branch = ctx.latest()
    merge = subprocess.run(["git", "-C", str(worktree), "merge", "--no-edit", ctx.main_branch],
                           capture_output=True, text=True, check=False)
    if merge.returncode != 0:
        subprocess.run(["git", "-C", str(worktree), "merge", "--abort"], capture_output=True, check=False)
        raise Refused(f"merge conflict merging {ctx.main_branch} into {branch}; the merge was aborted and the "
                      f"worktree kept at {worktree}:\n{merge.stdout.strip()}")
    implementation = ctx.product_dir(worktree) / "implementations" / f"{ctx.ticket_id}.md"
    proposal = section(implementation.read_text(encoding="utf-8"), "Proposed implementation")
    results = []
    for check in checks(proposal):
        if check.command is not None:
            print(f"$ {check.command}", file=sys.stderr)
            code = run_check(worktree, check.command)
            results.append({"criterion": check.criterion, "command": check.command, "exit_code": code})
    failed = [r for r in results if r["exit_code"] != 0]
    if failed:
        listed = "\n".join(f"  - {r['criterion']}: `{r['command']}` exited {r['exit_code']}" for r in failed)
        raise Refused(f"checks fail after merging {ctx.main_branch}; the worktree is kept at {worktree}:\n{listed}")
    return {"worktree": str(worktree), "branch": branch, "merged": ctx.main_branch, "results": results, "failed": []}


def merge(ctx: Context) -> dict:
    worktree, branch = ctx.latest()
    ticket = ctx.ticket(worktree)
    if ticket.status != "done":
        raise Refused(f"{ctx.ticket_id} is {ticket.status}, not done: complete it in the worktree first")
    implementation = ctx.product_dir(worktree) / "implementations" / f"{ctx.ticket_id}.md"
    implementation.unlink(missing_ok=True)
    git(worktree, "add", "-A")
    if staged(worktree):
        git(worktree, "commit", "-q", "-m", f"{ctx.ticket_id}: done")
    if git(ctx.main, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        raise Refused(f"the main working tree ({ctx.main}) has uncommitted changes; commit or stash them first")
    git(ctx.main, "merge", "--squash", branch)
    git(ctx.main, "commit", "-q", "-m", f"{ctx.ticket_id}: {ticket.title}")
    sha = git(ctx.main, "rev-parse", "--short", "HEAD").stdout.strip()
    git(ctx.main, "worktree", "remove", str(worktree))
    git(ctx.main, "branch", "-D", branch)
    return {"commit": sha, "branch": ctx.main_branch, "removed_worktree": str(worktree), "deleted_branch": branch}


def send_back(ctx: Context) -> dict:
    worktree, branch = ctx.latest()
    ticket = ctx.ticket(worktree)
    if ticket.status != "clarifying":
        raise Refused(f"{ctx.ticket_id} is {ticket.status} in the worktree, not clarifying")
    target = ctx.main / ticket.path.relative_to(worktree)
    target.write_text(ticket.path.read_text(encoding="utf-8"), encoding="utf-8")
    git(ctx.main, "add", "--", str(target))
    git(ctx.main, "commit", "-q", "-m", f"{ctx.ticket_id}: back to clarifying", "--", str(target))
    return {"product_ticket": str(target), "kept_worktree": str(worktree), "kept_branch": branch}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("start", "claim on the main branch and create the worktree"),
                            ("path", "print the latest worktree"),
                            ("integrate", "merge the main branch in and run every check again"),
                            ("merge", "squash into the main branch and remove the worktree"),
                            ("send-back", "commit the return to clarifying on the main branch")]:
        commands.add_parser(name, help=help_text).add_argument("id", help="the product ticket's ID")
    args = parser.parse_args()

    try:
        ctx = Context(Path(args.product_dir), args.id)
        if args.command == "path":
            print(ctx.latest()[0])
            return 0
        action = {"start": start, "integrate": integrate, "merge": merge, "send-back": send_back}[args.command]
        print(json.dumps(action(ctx), indent=2))
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
