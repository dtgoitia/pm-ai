"""loop.py: the deterministic part of /dev-implement, which drives the implementation loop (PDR-0010, PDR-0011).

  next <ID>     read the latest worktree's implementation ticket; at a *_verified status apply the transition the
                notes call for (counting failures), move past the in-between statuses, and say what comes next:
                run a step skill, complete and merge, or stop for the user
  resume <ID>   reset both failure counts, then the same as next
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2]
LOOP = SCRIPTS / "skills" / "dev-implement" / "scripts" / "loop.py"
WORKTREE = SCRIPTS / "scripts" / "worktree.py"
TICKET = "---\nid: F-0001\ntitle: Parse\ntype: feature\nstatus: {status}\n---\n\n## Acceptance criteria\n\n- [ ] F-0001-1: parses\n"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def worktree(tmp_path: Path) -> Path:
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    ticket = repo / "product" / "tickets" / "F-0001-parse.md"
    ticket.write_text(TICKET.format(status="ready"))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    ticket.write_text(TICKET.format(status="in_progress"))
    started = subprocess.run([sys.executable, str(WORKTREE), "--product-dir", str(repo / "product"), "start", "F-0001"],
                             capture_output=True, text=True, check=True, cwd=repo)
    return Path(json.loads(started.stdout)["worktree"])


def set_ticket(worktree: Path, status: str, impl_notes: str = "", product_notes: str = "",
               impl_failures: int = 0, product_failures: int = 0) -> Path:
    path = worktree / "product" / "implementations" / "F-0001.md"
    text = path.read_text()
    text = text.replace("status: designing_implementation", f"status: {status}")
    text = text.replace("implementation_verification_failures: 0", f"implementation_verification_failures: {impl_failures}")
    text = text.replace("product_verification_failures: 0", f"product_verification_failures: {product_failures}")
    text = text.replace("## Implementation verification notes\n", f"## Implementation verification notes\n\n{impl_notes}\n")
    text = text.replace("## Product verification notes\n", f"## Product verification notes\n\n{product_notes}\n")
    path.write_text(text)
    git(worktree, "commit", "-q", "-am", "state")
    return path


def loop(worktree: Path, *args: str):
    repo = worktree.parents[1]
    return subprocess.run([sys.executable, str(LOOP), "--product-dir", str(repo / "product"), *args],
                          capture_output=True, text=True, check=False, cwd=repo)


def field(path: Path, name: str) -> str:
    return next(line for line in path.read_text().splitlines() if line.startswith(f"{name}:")).split(": ")[1]


def report_of(result) -> dict:
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@pytest.mark.parametrize("status, skill", [
    ("designing_implementation", "/dev-design"), ("tasking_up", "/dev-task-up"), ("coding", "/dev-code"),
    ("verifying_implementation", "/dev-verify-implementation"), ("verifying_product", "/dev-verify-product"),
])
def test_a_step_status_runs_its_skill(worktree, status, skill):
    set_ticket(worktree, status)

    report = report_of(loop(worktree, "next", "F-0001"))

    assert report["action"] == "run"
    assert report["skill"] == skill
    assert report["status"] == status
    assert report["worktree"] == str(worktree)


@pytest.mark.parametrize("status, after, skill", [
    ("implementation_designed", "tasking_up", "/dev-task-up"),
    ("tasked_up", "coding", "/dev-code"),
    ("coded", "verifying_implementation", "/dev-verify-implementation"),
])
def test_an_in_between_status_moves_on(worktree, status, after, skill):
    path = set_ticket(worktree, status)

    report = report_of(loop(worktree, "next", "F-0001"))

    assert (report["status"], report["skill"]) == (after, skill)
    assert field(path, "status") == after


def test_implementation_verified_without_errors_hands_over_to_product_verification(worktree):
    path = set_ticket(worktree, "implementation_verified", impl_notes="No errors found", impl_failures=2)

    report = report_of(loop(worktree, "next", "F-0001"))

    assert (report["status"], report["skill"]) == ("verifying_product", "/dev-verify-product")
    assert field(path, "implementation_verification_failures") == "0"
    assert git(worktree, "status", "--porcelain") == ""


def test_implementation_verified_with_errors_loops_back_to_task_up(worktree):
    path = set_ticket(worktree, "implementation_verified", impl_notes="- `parser.py`: missing", impl_failures=1)

    report = report_of(loop(worktree, "next", "F-0001"))

    assert (report["status"], report["skill"]) == ("tasking_up", "/dev-task-up")
    assert field(path, "implementation_verification_failures") == "2"


def test_product_verified_with_errors_loops_back_to_design(worktree):
    path = set_ticket(worktree, "product_verified", product_notes="- F-0001-1: `pytest` fails: nothing parsed")

    report = report_of(loop(worktree, "next", "F-0001"))

    assert (report["status"], report["skill"]) == ("designing_implementation", "/dev-design")
    assert field(path, "product_verification_failures") == "1"


def test_product_verified_without_errors_completes(worktree):
    path = set_ticket(worktree, "product_verified", product_notes="No errors found")

    report = report_of(loop(worktree, "next", "F-0001"))

    assert report["action"] == "complete"
    assert report["status"] == "product_verified"
    assert field(path, "status") == "product_verified"


@pytest.mark.parametrize("status, notes, count_field", [
    ("implementation_verified", {"impl_notes": "- still wrong", "impl_failures": 2}, "implementation_verification_failures"),
    ("product_verified", {"product_notes": "- F-0001-1: still unmet", "product_failures": 2}, "product_verification_failures"),
])
def test_the_third_failure_in_a_row_stops_for_the_user(worktree, status, notes, count_field):
    path = set_ticket(worktree, status, **notes)

    report = report_of(loop(worktree, "next", "F-0001"))

    assert report["action"] == "stop"
    assert "3 times in a row" in report["reason"]
    assert field(path, "status") == status
    assert field(path, count_field) == "3"
    assert git(worktree, "status", "--porcelain") == ""


def test_resume_resets_the_failure_counts(worktree):
    path = set_ticket(worktree, "implementation_verified", impl_notes="- still wrong", impl_failures=3, product_failures=1)

    report = report_of(loop(worktree, "resume", "F-0001"))

    assert (report["status"], report["skill"]) == ("tasking_up", "/dev-task-up")
    assert field(path, "implementation_verification_failures") == "1"  # reset to 0, then this failure
    assert field(path, "product_verification_failures") == "0"


def test_resume_refuses_a_ticket_without_a_worktree(tmp_path):
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    (repo / "product" / "tickets" / "F-0001-parse.md").write_text(TICKET.format(status="in_progress"))

    result = subprocess.run([sys.executable, str(LOOP), "--product-dir", str(repo / "product"), "resume", "F-0001"],
                            capture_output=True, text=True, check=False, cwd=repo)

    assert result.returncode == 2
    assert "no worktree" in result.stderr
