"""verify_implementation.py: the deterministic part of /dev-verify-implementation.

  start <ID> [--base B]   clear the notes; JSON: design, checks, tasks, files changed since the branch left B
  run-checks <ID>         run every check; JSON: each one's exit code
  write-notes <ID>        replace the notes with stdin: list items, or "No errors found"
  finish <ID>             verifying_implementation -> implementation_verified, once notes are written
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "skills" / "dev-verify-implementation" / "scripts" / "verify_implementation.py"
CHECKS = "- F-0001-1: `echo noisy test output`\n- F-0001-2: `exit 3`\n- F-0001-3: not deterministically checkable: wording"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    (repo / "product" / "tickets" / "F-0001-a.md").write_text(
        "---\nid: F-0001\ntitle: a\ntype: feature\nstatus: in_progress\n---\n", encoding="utf-8")
    (repo / "old.py").write_text("old\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    # like `worktree.py start`: the work happens in its own worktree, while the main working tree stays on main
    worktree = repo / ".worktrees" / "F-0001-1"
    git(repo, "worktree", "add", "-q", "-b", "dev/F-0001-1", str(worktree))
    (worktree / "product" / "implementations").mkdir()
    return worktree


@pytest.fixture
def implementation(repo: Path):
    path = repo / "product" / "implementations" / "F-0001.md"

    def write(status="verifying_implementation", notes="", product_notes="- F-0001-2: unmet"):
        path.write_text(
            f"---\nproduct_ticket: F-0001\nstatus: {status}\nimplementation_verification_failures: 0\n"
            f"product_verification_failures: 0\n---\n\n# Implementation of F-0001\n\n"
            f"## Proposed implementation\n\nA parser.\n\n### Checks\n\n{CHECKS}\n\n## Tasks\n\n- [x] 1. parser\n\n"
            f"## Implementation verification notes\n\n{notes}\n\n## Product verification notes\n\n{product_notes}\n",
            encoding="utf-8")
        (repo / "parser.py").write_text("x = 1\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "work")
        return path

    return write


def run(repo: Path, *args: str, stdin: str = ""):
    return subprocess.run([sys.executable, str(SCRIPT), "--product-dir", str(repo / "product"), *args],
                          input=stdin, capture_output=True, text=True, check=False)


def notes_of(path: Path) -> str:
    text = path.read_text()
    return text.split("## Implementation verification notes\n", 1)[1].split("## Product verification notes", 1)[0].strip()


def status_of(path: Path) -> str:
    return next(line for line in path.read_text().splitlines() if line.startswith("status:")).split(": ")[1]


def test_start_reports_the_design_and_the_branch_changes_and_clears_old_notes(repo, implementation):
    path = implementation(notes="- stale error from the last pass")
    (repo / "uncommitted.py").write_text("y\n")

    result = run(repo, "start", "F-0001")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert "A parser." in report["proposed_implementation"]
    assert [c["criterion"] for c in report["checks"]] == ["F-0001-1", "F-0001-2", "F-0001-3"]
    assert report["tasks"] == [{"number": 1, "done": True, "text": "parser"}]
    assert report["base"] == "main"
    changed = {c["path"] for c in report["changed_files"]}
    assert {"parser.py", "uncommitted.py", "product/implementations/F-0001.md"} <= changed
    assert "old.py" not in changed
    assert notes_of(path) == ""


@pytest.mark.parametrize("args", [["start", "F-0001"], ["run-checks", "F-0001"], ["write-notes", "F-0001"],
                                  ["finish", "F-0001"]])
def test_refuses_any_status_but_verifying_implementation(repo, implementation, args):
    path = implementation(status="coding", notes="- old")
    before = path.read_text()

    result = run(repo, *args, stdin="No errors found\n")

    assert result.returncode == 1
    assert "F-0001 is coding" in result.stderr
    assert path.read_text() == before


def test_run_checks_runs_every_command_and_reports_failures(repo, implementation):
    implementation()

    result = run(repo, "run-checks", "F-0001")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert [(r["criterion"], r["exit_code"], r["passed"]) for r in report["results"]] == [
        ("F-0001-1", 0, True), ("F-0001-2", 3, False)]
    assert report["failed"] == ["F-0001-2"]
    assert report["not_checkable"] == ["F-0001-3"]


def test_write_notes_replaces_only_its_notes(repo, implementation):
    path = implementation(notes="- old")
    before = path.read_text()

    result = run(repo, "write-notes", "F-0001", stdin="- `parser.py`: missing the error case (Proposed implementation: parser)\n")

    assert result.returncode == 0, result.stderr
    assert path.read_text() == before.replace("- old\n", "- `parser.py`: missing the error case (Proposed implementation: parser)\n")


def test_write_notes_accepts_no_errors_found(repo, implementation):
    path = implementation()

    assert run(repo, "write-notes", "F-0001", stdin="No errors found\n").returncode == 0

    assert notes_of(path) == "No errors found"


@pytest.mark.parametrize("notes", ["", "some prose", "- an error\nand prose"])
def test_write_notes_refuses_anything_else(repo, implementation, notes):
    path = implementation(notes="- old")

    result = run(repo, "write-notes", "F-0001", stdin=notes)

    assert result.returncode == 1
    assert notes_of(path) == "- old"


def test_finish_moves_to_implementation_verified(repo, implementation):
    path = implementation(notes="No errors found")

    result = run(repo, "finish", "F-0001")

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["status: F-0001 verifying_implementation -> implementation_verified"]
    assert status_of(path) == "implementation_verified"


def test_finish_refuses_empty_notes(repo, implementation):
    path = implementation()

    result = run(repo, "finish", "F-0001")

    assert result.returncode == 1
    assert "no outcome" in result.stderr
    assert status_of(path) == "verifying_implementation"


def test_start_compares_with_the_main_working_trees_branch_by_default(tmp_path):
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "trunk")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    (repo / "product" / "tickets" / "F-0001-a.md").write_text(
        "---\nid: F-0001\ntitle: a\ntype: feature\nstatus: in_progress\n---\n", encoding="utf-8")
    (repo / "old.py").write_text("old\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    worktree = repo / ".worktrees" / "F-0001-1"
    git(repo, "worktree", "add", "-q", "-b", "dev/F-0001-1", str(worktree))
    (worktree / "product" / "implementations").mkdir()
    (worktree / "product" / "implementations" / "F-0001.md").write_text(
        "---\nproduct_ticket: F-0001\nstatus: verifying_implementation\n---\n\n## Proposed implementation\n\n"
        "## Implementation verification notes\n", encoding="utf-8")
    (worktree / "parser.py").write_text("x\n")

    result = run(worktree, "start", "F-0001")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["base"] == "trunk"
    changed = {c["path"] for c in report["changed_files"]}
    assert "parser.py" in changed
    assert "old.py" not in changed
