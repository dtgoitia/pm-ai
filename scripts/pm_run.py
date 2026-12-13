#!/usr/bin/env python3
"""One git worktree and branch per run of a PM skill that writes to product/ (F-0025).

  open <skill> [<ID>]  from the main working tree: resume the PM worktree whose
                       run is on <ID>, if there is one; otherwise create
                       .worktrees/pm-<skill>-<n>/
                       on a new branch pm/<skill>-<n> from the main branch, and
                       record the run's skill and ticket in pm-run.json, in the
                       worktree's own git directory
  ticket <ID>          from a PM worktree: record the run's ticket once it's known
  list                 every PM worktree: ticket, skill, worktree, branch, created_at
  close [--message M]  from a PM worktree: commit the product directory on the
                       run's branch, give each ticket or decision it added whose
                       ID is taken on the main branch the next free one (file
                       renamed, references in the run's changes updated), merge the main branch into it (refused and
                       aborted on a conflict), squash it into one commit on the
                       main branch (none if the run changed nothing; message M,
                       or `<ticket> pm: <skill>`), then remove the worktree and
                       the branch

<skill> is the skill's name, with or without its `pm-` / `dev-` prefix:
capture, refine, complete, deprecate, debug, lint or semantic-lint.
From any other worktree (an implementation worktree, where /dev-implement runs
/pm-complete, or a PM worktree a run already opened), `open` changes nothing and
prints that worktree with `"nested": true`. So does `close` from an
implementation worktree: that work is already isolated, and whoever opened it
commits it. Refusals (exit 1) change nothing.
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_common import FRONTMATTER_ID_RE, ID_RE, used_numbers  # noqa: E402
from pm_implementations import Refused, git  # noqa: E402
from pm_tickets import parse_frontmatter  # noqa: E402
from worktree import WORKTREES, exclude_worktrees, staged  # noqa: E402

SKILLS = ("capture", "refine", "complete", "deprecate", "debug", "lint", "semantic-lint")
BRANCH_PREFIX = "pm/"
RECORD = "pm-run.json"


def skill_name(skill: str) -> str:
    name = skill.removeprefix("pm-").removeprefix("dev-")
    if name not in SKILLS:
        raise Refused(f"unknown skill {skill!r}; one of: {', '.join(SKILLS)}")
    return name


def worktrees(repo: Path) -> list[tuple[Path, str | None]]:
    """Every worktree of the repository, the main working tree first, with its branch (None if detached)."""
    entries: list[tuple[Path, str | None]] = []
    for line in git(repo, "worktree", "list", "--porcelain").stdout.splitlines():
        if line.startswith("worktree "):
            entries.append((Path(line.removeprefix("worktree ")), None))
        elif line.startswith("branch ") and entries:
            entries[-1] = (entries[-1][0], line.removeprefix("branch refs/heads/"))
    return entries


def toplevel(cwd: Path) -> Path:
    return Path(git(cwd, "rev-parse", "--show-toplevel").stdout.strip())


def main_tree(cwd: Path) -> Path:
    return worktrees(cwd)[0][0]


def record_path(worktree: Path) -> Path:
    return Path(git(worktree, "rev-parse", "--absolute-git-dir").stdout.strip()) / RECORD


def read_record(worktree: Path) -> dict:
    try:
        return json.loads(record_path(worktree).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def write_record(worktree: Path, record: dict) -> None:
    record_path(worktree).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def runs(cwd: Path) -> list[dict]:
    """Every PM worktree that still exists, oldest run first."""
    found = []
    for path, branch in worktrees(cwd)[1:]:
        if branch is None or not branch.startswith(BRANCH_PREFIX) or not path.is_dir():
            continue
        record = read_record(path)
        found.append({"ticket": record.get("ticket"), "skill": record.get("skill"), "worktree": str(path),
                      "branch": branch, "created_at": record.get("created_at")})
    return sorted(found, key=lambda run: run_number(run["branch"]))


def run_number(name: str) -> int:
    """The run number at the end of a PM branch or worktree name (`pm/refine-3` → 3), 0 if none."""
    number = name.rsplit("-", 1)[-1]
    return int(number) if number.isdigit() else 0


def next_number(main: Path) -> int:
    names = git(main, "branch", "--list", f"{BRANCH_PREFIX}*", "--format=%(refname:short)").stdout.split()
    root = main / WORKTREES
    if root.is_dir():
        names += [p.name for p in root.glob("pm-*")]
    return max(map(run_number, names), default=0) + 1


def nested(cwd: Path) -> dict | None:
    """The worktree the current directory is in, when it is neither the main working tree nor a PM worktree's own
    run to close: an implementation worktree, whose work /dev-implement commits, is already isolated."""
    root = toplevel(cwd)
    if root.resolve() == main_tree(cwd).resolve():
        return None
    branch = git(root, "branch", "--show-current").stdout.strip() or None
    return {"worktree": str(root), "branch": branch, "nested": True}


def open_run(cwd: Path, skill: str, ticket: str | None) -> dict:
    skill = skill_name(skill)
    inside = nested(cwd)
    if inside is not None:  # an implementation worktree, or a PM run already open (a skill started by another)
        return inside
    if ticket is not None:
        leftover = next((run for run in runs(cwd) if run["ticket"] == ticket), None)
        if leftover is not None:
            return {**leftover, "resumed": True}
    main = main_tree(cwd)
    main_branch = git(main, "symbolic-ref", "--short", "HEAD").stdout.strip()
    exclude_worktrees(main)
    n = next_number(main)
    worktree, branch = main / WORKTREES / f"pm-{skill}-{n}", f"{BRANCH_PREFIX}{skill}-{n}"
    git(main, "worktree", "add", "-q", "-b", branch, str(worktree), main_branch)
    write_record(worktree, {"skill": skill, "ticket": ticket,
                            "created_at": datetime.now().astimezone().isoformat(timespec="seconds")})
    return {"worktree": str(worktree), "branch": branch, "skill": skill, "ticket": ticket, "resumed": False}


def current_run(cwd: Path) -> tuple[Path, str]:
    """The PM worktree the current directory is in, and its branch; refuses anywhere else."""
    root = toplevel(cwd)
    for path, branch in worktrees(cwd)[1:]:
        if path.resolve() == root.resolve() and branch and branch.startswith(BRANCH_PREFIX):
            return path, branch
    raise Refused(f"{root} isn't a PM worktree; run it from the worktree `open` printed")


def set_ticket(cwd: Path, ticket: str) -> dict:
    worktree, branch = current_run(cwd)
    record = read_record(worktree)
    record["ticket"] = ticket
    write_record(worktree, record)
    return {"worktree": str(worktree), "branch": branch, "skill": record.get("skill"), "ticket": ticket}


def numbers_on(repo: Path, rev: str, product: Path) -> dict[str, set[int]]:
    """The ID numbers used on `rev` under the product directory, by prefix: in file names and frontmatter `id:`."""
    numbers: dict[str, set[int]] = {}
    for path in git(repo, "ls-tree", "-r", "--name-only", rev, "--", str(product)).stdout.splitlines():
        found = ID_RE.findall(Path(path).name)
        if path.endswith(".md"):
            found += FRONTMATTER_ID_RE.findall(git(repo, "show", f"{rev}:{path}").stdout)
        for prefix, number in found:
            numbers.setdefault(prefix, set()).add(int(number))
    return numbers


def ids_on(repo: Path, rev: str, product: Path) -> set[str]:
    """The frontmatter IDs of the ticket and decision files on `rev`."""
    paths = git(repo, "ls-tree", "-r", "--name-only", rev, "--", str(product / "tickets"),
                str(product / "decisions")).stdout.splitlines()
    return {i for p in paths if p.endswith(".md")
            if isinstance(i := parse_frontmatter(git(repo, "show", f"{rev}:{p}").stdout).get("id"), str)}


def renumber(worktree: Path, main_branch: str, product: Path) -> list[dict]:
    """Give each ticket or decision the run added whose ID is taken on the main branch the next free number:
    its file is renamed, and the old ID is replaced in every file the run changed. The run forked before the main
    branch's copy of that ID existed, so every occurrence in its changes means its own ticket."""
    base = git(worktree, "merge-base", "HEAD", main_branch).stdout.strip()
    added = git(worktree, "diff", "--name-only", "--diff-filter=A", base, "HEAD", "--",
                str(product / "tickets"), str(product / "decisions")).stdout.splitlines()
    taken = ids_on(worktree, main_branch, product)
    collisions = []
    for path in added:
        file_id = parse_frontmatter((worktree / path).read_text(encoding="utf-8")).get("id")
        if isinstance(file_id, str) and file_id in taken:
            collisions.append((path, file_id))
    if not collisions:
        return []

    on_main = numbers_on(worktree, main_branch, product)
    renumbered = []
    for path, old in collisions:
        prefix, digits = old.rsplit("-", 1)
        used = on_main.setdefault(prefix, set())
        used |= used_numbers(worktree / product, prefix)
        new = f"{prefix}-{max(used) + 1:0{len(digits)}d}"
        used.add(int(new.rsplit("-", 1)[1]))
        name = Path(path).name
        target = str(Path(path).with_name(new + name.removeprefix(old))) if name.startswith(old) else path
        if target != path:
            git(worktree, "mv", path, target)
        pattern = re.compile(rf"\b{re.escape(old)}\b")
        for changed in git(worktree, "diff", "--name-only", base, "--", str(product)).stdout.splitlines():
            file = worktree / changed
            if file.is_file():
                text = file.read_text(encoding="utf-8")
                if pattern.search(text):
                    file.write_text(pattern.sub(new, text), encoding="utf-8")
        renumbered.append({"from": old, "to": new, "path": target})
    git(worktree, "add", "-A", "--", str(product))
    listed = ", ".join(f"{r['from']} -> {r['to']}" for r in renumbered)
    git(worktree, "commit", "-q", "-m", f"renumber IDs taken on {main_branch}: {listed}")
    return renumbered


def close_run(cwd: Path, product_dir: Path, message: str | None) -> dict:
    inside = nested(cwd)
    if inside is not None and not (inside["branch"] or "").startswith(BRANCH_PREFIX):
        return inside  # an implementation worktree: /dev-implement commits its work
    worktree, branch = current_run(cwd)
    main = main_tree(cwd)
    main_branch = git(main, "symbolic-ref", "--short", "HEAD").stdout.strip()
    record = read_record(worktree)

    product = product_dir.resolve().relative_to(worktree.resolve())
    git(worktree, "add", "-A", "--", str(product))
    if staged(worktree):
        git(worktree, "commit", "-q", "-m", f"{record.get('ticket') or branch}: {record.get('skill')} run")
    leftover = git(worktree, "status", "--porcelain").stdout.strip()
    if leftover:
        raise Refused(f"the run's worktree ({worktree}) has changes outside {product}; move or delete them "
                      f"first:\n{leftover}")
    renumbered = renumber(worktree, main_branch, product)

    merge = subprocess.run(["git", "-C", str(worktree), "merge", "--no-edit", main_branch],
                           capture_output=True, text=True, check=False)
    if merge.returncode != 0:
        subprocess.run(["git", "-C", str(worktree), "merge", "--abort"], capture_output=True, check=False)
        raise Refused(f"merge conflict merging {main_branch} into {branch}; the merge was aborted and the "
                      f"worktree kept at {worktree}:\n{merge.stdout.strip()}")

    commit = None
    if subprocess.run(["git", "-C", str(main), "diff", "--quiet", main_branch, branch], check=False).returncode:
        if git(main, "status", "--porcelain", "--untracked-files=no").stdout.strip():
            raise Refused(f"the main working tree ({main}) has uncommitted changes; commit or stash them first")
        default = f"{record['ticket']} pm: {record.get('skill')}" if record.get("ticket") else f"pm: {record.get('skill')}"
        git(main, "merge", "--squash", branch)
        git(main, "commit", "-q", "-m", message or default)
        commit = git(main, "rev-parse", "--short", "HEAD").stdout.strip()

    git(main, "worktree", "remove", str(worktree))
    git(main, "branch", "-D", branch)
    return {"commit": commit, "renumbered": renumbered, "branch": main_branch, "removed_worktree": str(worktree), "deleted_branch": branch}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--product-dir", default="product", help="product directory (default: ./product)")
    commands = parser.add_subparsers(dest="command", required=True)
    opener = commands.add_parser("open", help="open a run in its own worktree")
    opener.add_argument("skill", help="the skill running, e.g. refine or pm-refine")
    opener.add_argument("id", nargs="?", help="the ticket the run works on, when known")
    commands.add_parser("ticket", help="record the run's ticket").add_argument("id", help="the ticket's ID")
    commands.add_parser("list", help="list every PM worktree")
    closer = commands.add_parser("close", help="squash the run into the main branch and remove its worktree")
    closer.add_argument("--message", help="the commit message (default: `<ticket> pm: <skill>`)")
    args = parser.parse_args()

    cwd = Path.cwd()
    try:
        if args.command == "open":
            result: dict | list = open_run(cwd, args.skill, args.id)
        elif args.command == "ticket":
            result = set_ticket(cwd, args.id)
        elif args.command == "close":
            result = close_run(cwd, Path(args.product_dir), args.message)
        else:
            result = runs(cwd)
        print(json.dumps(result, indent=2))
    except Refused as refused:
        print(f"error: {refused}", file=sys.stderr)
        return refused.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
