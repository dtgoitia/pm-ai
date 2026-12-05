"""Read and change implementation tickets (product/implementations/<product ticket ID>.md).

Shared by the dev-* skills. Status changes only follow the implementation
loop's transitions (PDR-0010), and tasks are a numbered checklist whose
numbers are never reused (PDR-0009).
"""

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from pm_tickets import IMPLEMENTATION_STATUSES, parse_frontmatter, set_field

# The status changes the loop allows, from each status (README lifecycle, PDR-0010).
TRANSITIONS: dict[str, tuple[str, ...]] = {
    "designing_implementation": ("implementation_designed",),
    "implementation_designed": ("tasking_up",),
    "tasking_up": ("tasked_up",),
    "tasked_up": ("coding",),
    "coding": ("coded",),
    "coded": ("verifying_implementation",),
    "verifying_implementation": ("implementation_verified",),
    "implementation_verified": ("verifying_product", "tasking_up"),
    "verifying_product": ("product_verified",),
    "product_verified": ("designing_implementation",),
}
assert set(TRANSITIONS) == set(IMPLEMENTATION_STATUSES)

TASK_RE = re.compile(r"^- \[([ xX])\] (\d+)\. (.*)$")
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


class Refused(Exception):
    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code


@dataclass
class Task:
    number: int
    done: bool
    text: str


def implementation_path(product_dir: Path, product_ticket: str) -> Path:
    path = product_dir / "implementations" / f"{product_ticket}.md"
    if not path.is_file():
        raise Refused(f"no implementation ticket for {product_ticket} ({path})", code=2)
    return path


def read_status(path: Path) -> str | None:
    status = parse_frontmatter(path.read_text(encoding="utf-8")).get("status")
    return status if isinstance(status, str) and status else None


def require_status(path: Path, product_ticket: str, status: str) -> None:
    current = read_status(path)
    if current != status:
        raise Refused(f"{product_ticket} is {current or 'without a status'}, not {status} ({path})")


def move(path: Path, from_status: str, to_status: str) -> None:
    """Change the status from `from_status` to `to_status`, if the ticket is there and the loop allows it."""
    if to_status not in TRANSITIONS.get(from_status, ()):
        raise Refused(f"the implementation loop doesn't allow {from_status} -> {to_status}")
    current = read_status(path)
    if current != from_status:
        raise Refused(f"{path.stem} is {current or 'without a status'}, not {from_status} ({path})")
    set_field(path, "status", to_status)
    commit_on_development_branch(path, f"{path.stem}: {from_status} -> {to_status}")


DEVELOPMENT_BRANCH_PREFIX = "dev/"


def commit_on_development_branch(path: Path, message: str) -> None:
    """On a development branch (`dev/…`, PDR-0012), commit everything with the status change: the status
    and what the step just wrote. Elsewhere (no git, another branch) nothing is committed."""

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", "-C", str(path.parent), *args], capture_output=True, text=True, check=False)

    branch = run("rev-parse", "--abbrev-ref", "HEAD")
    if branch.returncode != 0 or not branch.stdout.strip().startswith(DEVELOPMENT_BRANCH_PREFIX):
        return
    run("add", "-A", ":/")
    if run("diff", "--cached", "--quiet").returncode != 0:
        result = run("commit", "-q", "-m", message)
        if result.returncode != 0:
            raise Refused(f"couldn't commit the status change: {result.stderr.strip()}")


def _section_bounds(lines: list[str], name: str) -> tuple[int, int] | None:
    """(first line after the heading, index of the next heading) of `## <name>`, or None."""
    start = next((i + 1 for i, line in enumerate(lines) if line.rstrip() == f"## {name}"), None)
    if start is None:
        return None
    end = next((i for i in range(start, len(lines)) if re.match(r"^#{1,2} ", lines[i])), len(lines))
    return start, end


def section(text: str, name: str) -> str:
    """The content of `## <name>`, without HTML comments and surrounding blank lines ("" if missing)."""
    lines = text.splitlines()
    bounds = _section_bounds(lines, name)
    if bounds is None:
        return ""
    return COMMENT_RE.sub("", "\n".join(lines[bounds[0]:bounds[1]])).strip()


def tasks(text: str) -> list[Task]:
    return [Task(int(m.group(2)), m.group(1) != " ", m.group(3))
            for line in section(text, "Tasks").splitlines() if (m := TASK_RE.match(line))]


LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)]) ")


def _append_lines(text: str, name: str, new_lines: list[str]) -> str:
    """Append lines at the end of `## <name>`, after its last non-blank line, keeping one blank line before
    the next heading. A list continues without a blank line; anything else gets one before the new lines."""
    lines = text.splitlines(keepends=True)
    bounds = _section_bounds([line.rstrip("\r\n") for line in lines], name)
    if bounds is None:
        raise Refused(f"there is no `## {name}` section")
    start, end = bounds
    last = end
    while last > start and not lines[last - 1].strip():
        last -= 1
    previous = lines[last - 1] if last > start else ""
    if last > start and not previous.endswith("\n"):
        lines[last - 1] += "\n"
    separator = [] if last > start and LIST_ITEM_RE.match(previous) else ["\n"]
    trailing = ["\n"] if end < len(lines) else []
    lines[last:end] = [*separator, *(f"{line}\n" for line in new_lines), *trailing]
    return "".join(lines)


def append_to_section(text: str, name: str, new_lines: list[str]) -> str:
    """Append lines (e.g. `- item`) at the end of `## <name>`."""
    return _append_lines(text, name, new_lines)


def replace_section(text: str, name: str, content: str) -> str:
    """Replace everything between `## <name>` and the next heading with `content`."""
    lines = text.splitlines(keepends=True)
    bounds = _section_bounds([line.rstrip("\r\n") for line in lines], name)
    if bounds is None:
        raise Refused(f"there is no `## {name}` section")
    start, end = bounds
    body = ["\n", content.strip("\n") + "\n"] if content.strip() else []
    lines[start:end] = [*body, *(["\n"] if end < len(lines) else [])]
    return "".join(lines)


def check_task(text: str, number: int) -> str:
    """Check task <number> off (`- [ ]` -> `- [x]`), changing nothing else."""
    lines = text.splitlines(keepends=True)
    bounds = _section_bounds([line.rstrip("\r\n") for line in lines], "Tasks")
    if bounds is None:
        raise Refused("there is no `## Tasks` section")
    for i in range(*bounds):
        m = TASK_RE.match(lines[i].rstrip("\r\n"))
        if m and int(m.group(2)) == number:
            lines[i] = lines[i].replace("- [ ] ", "- [x] ", 1)
            return "".join(lines)
    raise Refused(f"there is no task {number}")


def append_tasks(text: str, new: list[str]) -> tuple[str, list[int]]:
    """Append unchecked tasks to `## Tasks`, numbered from the highest existing number + 1."""
    new = [t.strip() for t in new if t.strip()]
    if not new:
        raise Refused("no tasks to append")
    first = max((t.number for t in tasks(text)), default=0) + 1
    numbers = list(range(first, first + len(new)))
    lines = [f"- [ ] {n}. {t}" for n, t in zip(numbers, new, strict=True)]
    return _append_lines(text, "Tasks", lines), numbers


# --- checks of the Proposed implementation (PDR-0008) ---------------------------------------

CHECK_RE = re.compile(r"^[-*+] ([A-Z]-\d{4,}-\d+): (?:`(.+)`|not deterministically checkable: (.+?))\s*$")
UNCHECKABLE = "not deterministically checkable"


@dataclass
class Check:
    criterion: str  # the acceptance criterion ID it covers
    command: str | None  # passes when it exits 0; None for an uncheckable criterion
    reason: str | None  # why the criterion isn't deterministically checkable


def _checks_lines(proposal: str) -> list[str] | None:
    lines = COMMENT_RE.sub("", proposal).splitlines()
    start = next((i + 1 for i, line in enumerate(lines) if line.rstrip() == "### Checks"), None)
    if start is None:
        return None
    end = next((i for i in range(start, len(lines)) if re.match(r"^#{1,3} ", lines[i])), len(lines))
    return lines[start:end]


def checks(proposal: str) -> list[Check]:
    """The checks listed under `### Checks` in a Proposed implementation:
    `- <criterion ID>: <command in backticks>` or `- <criterion ID>: not deterministically checkable: <why>`."""
    return [Check(m.group(1), m.group(2), m.group(3))
            for line in _checks_lines(proposal) or [] if (m := CHECK_RE.match(line))]


def coverage_problems(proposal: str, criterion_ids: list[str]) -> list[str]:
    """What keeps the checks from covering exactly the product ticket's acceptance criteria."""
    problems = [] if _checks_lines(proposal) is not None else ["there is no `### Checks` subsection"]
    named = [c.criterion for c in checks(proposal)]
    problems += [f"{i} is neither covered by a check nor marked as {UNCHECKABLE}" for i in criterion_ids if i not in named]
    problems += [f"a check names {i}, which isn't a criterion of the product ticket"
                 for i in dict.fromkeys(named) if i not in criterion_ids]
    return problems


# --- git -----------------------------------------------------------------------------------


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise Refused(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result


def repo_root(product_dir: Path) -> Path:
    """The root of the git repository (or worktree) holding the product directory."""
    return Path(git(product_dir, "rev-parse", "--show-toplevel").stdout.strip())


def main_branch(repo: Path) -> str:
    """The branch checked out in the repository's main working tree: the one /dev-implement claims tickets on
    and merges them into, whichever worktree `repo` is (PDR-0012)."""
    for line in git(repo, "worktree", "list", "--porcelain").stdout.splitlines():
        if line.startswith("branch "):
            return line.removeprefix("branch refs/heads/")
        if not line:  # end of the main working tree's entry: it has no branch (detached HEAD)
            break
    raise Refused("the main working tree has no branch checked out; pass the base branch explicitly")


def run_check(repo: Path, command: str) -> int:
    """Run a check command with a shell in the repository root; return its exit code.

    Its output goes to stderr, so it never mixes with a script's own output (e.g. JSON)."""
    return subprocess.run(command, shell=True, cwd=repo, check=False, stdout=2).returncode


# --- verification notes (PDR-0007) ------------------------------------------------------------

NO_ERRORS = "No errors found"


def notes_problem(notes: str) -> str | None:
    """Why `notes` isn't a valid verification outcome: list items, or exactly "No errors found"."""
    notes = notes.strip()
    if not notes:
        return "the notes are empty: write the errors found, or \"No errors found\""
    if notes == NO_ERRORS:
        return None
    for line in notes.splitlines():
        if line.strip() and not line.startswith(("- ", "  ")):
            return f"not a list item: {line!r}; write one `- ` item per error, or \"{NO_ERRORS}\""
    return None


JUDGED_HEADING = "Judged rather than checked:"
CRITERION_ITEM_RE = re.compile(r"^- [A-Z]-\d{4,}-\d+: ")


def product_notes_problem(notes: str, judged_ids: list[str]) -> str | None:
    """Why `notes` isn't a valid product verification outcome (PDR-0007, PDR-0008).

    The outcome is one `- <criterion ID>: …` item per unmet criterion, or exactly
    "No errors found", followed by a `Judged rather than checked:` list naming
    every criterion that isn't deterministically checkable.
    """
    notes = notes.strip()
    if not notes:
        return f"the notes are empty: write the unmet criteria, or \"{NO_ERRORS}\""
    head, _, judged = notes.partition(JUDGED_HEADING)
    head = head.strip()
    if head != NO_ERRORS:
        if not head:
            return f"the outcome is missing: write the unmet criteria, or \"{NO_ERRORS}\", before {JUDGED_HEADING!r}"
        for line in head.splitlines():
            if not line.strip() or line.startswith("  "):
                continue
            if not line.startswith("- "):
                return f"not a list item: {line!r}; write one `- <criterion ID>: …` item per unmet criterion"
            if not CRITERION_ITEM_RE.match(line):
                return f"each item must start with the criterion ID (`- F-0001-2: …`): {line!r}"
    listed = {m.group(0)[2:-2] for line in judged.splitlines() if (m := CRITERION_ITEM_RE.match(line))}
    for criterion in judged_ids:
        if criterion not in listed:
            return f"{criterion} isn't listed as judged: add it under {JUDGED_HEADING!r} with its verdict"
    return None
