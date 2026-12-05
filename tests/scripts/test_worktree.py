"""worktree.py: one git worktree and branch per implementation attempt (PDR-0012).

  start <ID>       commit the in_progress claim on the main branch, create .worktrees/<ID>-<n>/ on dev/<ID>-<n>,
                   exclude .worktrees/, and create the implementation ticket there
  path <ID>        the latest worktree of a ticket
  integrate <ID>   merge the main branch into the development branch and run every check again
  merge <ID>       squash the branch into one commit on the main branch, then remove the worktree and the branch
  send-back <ID>   commit the product ticket's return to clarifying on the main branch, keeping the worktree
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "worktree.py"
TICKET = "---\nid: F-0001\ntitle: Parse input\ntype: feature\nstatus: {status}\n---\n\n## Acceptance criteria\n\n- [ ] F-0001-1: parses\n"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    (repo / "product" / "tickets" / "F-0001-parse-input.md").write_text(TICKET.format(status="ready"))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    # what next_ticket.py does when it claims the ticket
    (repo / "product" / "tickets" / "F-0001-parse-input.md").write_text(TICKET.format(status="in_progress"))
    return repo


def run(repo: Path, *args: str, product: Path | None = None):
    return subprocess.run([sys.executable, str(SCRIPT), "--product-dir", str(product or repo / "product"), *args],
                          capture_output=True, text=True, check=False, cwd=repo)


def started(repo: Path) -> Path:
    result = run(repo, "start", "F-0001")
    assert result.returncode == 0, result.stderr
    return Path(json.loads(result.stdout)["worktree"])


def set_status(worktree: Path, status: str, checks: str = "- F-0001-1: `true`") -> Path:
    path = worktree / "product" / "implementations" / "F-0001.md"
    text = path.read_text().replace("status: designing_implementation", f"status: {status}")
    text = text.replace("### Checks\n", f"### Checks\n\n{checks}\n", 1)
    path.write_text(text)
    git(worktree, "commit", "-q", "-am", "work")
    return path


def test_start_commits_the_claim_and_creates_the_first_attempt(repo):
    result = run(repo, "start", "F-0001")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    worktree = repo / ".worktrees" / "F-0001-1"
    assert Path(report["worktree"]) == worktree
    assert report["branch"] == "dev/F-0001-1"
    assert report["main_branch"] == "main"
    assert git(repo, "log", "-1", "--format=%s", "main") == "F-0001: claim"
    assert git(repo, "status", "--porcelain") == ""
    assert git(worktree, "rev-parse", "--abbrev-ref", "HEAD") == "dev/F-0001-1"
    implementation = worktree / "product" / "implementations" / "F-0001.md"
    assert "status: designing_implementation" in implementation.read_text()
    assert "product_ticket: F-0001" in implementation.read_text()
    assert git(worktree, "status", "--porcelain") == ""
    assert ".worktrees/" in (repo / ".git" / "info" / "exclude").read_text().splitlines()


def test_start_refuses_an_unclaimed_ticket(repo):
    (repo / "product" / "tickets" / "F-0001-parse-input.md").write_text(TICKET.format(status="ready"))

    result = run(repo, "start", "F-0001")

    assert result.returncode == 1
    assert "F-0001 is ready, not in_progress" in result.stderr


def test_a_later_attempt_takes_the_next_number(repo):
    worktree = started(repo)
    git(repo, "worktree", "remove", "--force", str(worktree))  # the branch dev/F-0001-1 is kept

    result = run(repo, "start", "F-0001")

    assert json.loads(result.stdout)["branch"] == "dev/F-0001-2"
    assert git(repo, "log", "-1", "--format=%s", "main") == "F-0001: claim"  # nothing new to claim: no empty commit


def test_path_finds_the_latest_worktree(repo):
    worktree = started(repo)

    result = run(repo, "path", "F-0001")

    assert result.returncode == 0
    assert result.stdout.strip() == str(worktree)


def test_status_changes_are_committed_on_the_development_branch(repo):
    worktree = started(repo)
    (worktree / "parser.py").write_text("x\n")
    sys.path.insert(0, str(SCRIPT.parent))
    from pm_implementations import move

    move(worktree / "product" / "implementations" / "F-0001.md", "designing_implementation", "implementation_designed")

    assert git(worktree, "log", "-1", "--format=%s") == "F-0001: designing_implementation -> implementation_designed"
    assert "parser.py" in git(worktree, "show", "--name-only", "--format=", "HEAD").split()
    assert git(worktree, "status", "--porcelain") == ""


def test_integrate_merges_main_and_runs_every_check(repo):
    worktree = started(repo)
    set_status(worktree, "product_verified")
    (repo / "other.py").write_text("from main\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "meanwhile on main")

    result = run(repo, "integrate", "F-0001")

    assert result.returncode == 0, result.stderr
    assert (worktree / "other.py").exists()
    assert json.loads(result.stdout)["failed"] == []


def test_integrate_refuses_a_failing_check_and_keeps_the_worktree(repo):
    worktree = started(repo)
    set_status(worktree, "product_verified", checks="- F-0001-1: `exit 1`")

    result = run(repo, "integrate", "F-0001")

    assert result.returncode == 1
    assert "F-0001-1" in result.stderr
    assert worktree.exists()


def test_integrate_refuses_a_merge_conflict_and_leaves_no_merge_in_progress(repo):
    worktree = started(repo)
    set_status(worktree, "product_verified")
    (worktree / "same.py").write_text("branch\n")
    git(worktree, "add", "-A")
    git(worktree, "commit", "-q", "-m", "branch side")
    (repo / "same.py").write_text("main\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "main side")

    result = run(repo, "integrate", "F-0001")

    assert result.returncode == 1
    assert "conflict" in result.stderr
    assert worktree.exists()
    assert git(worktree, "status", "--porcelain") == ""


def test_merge_squashes_into_one_commit_and_cleans_up(repo):
    worktree = started(repo)
    set_status(worktree, "product_verified")
    (worktree / "parser.py").write_text("x\n")
    ticket = worktree / "product" / "tickets" / "F-0001-parse-input.md"
    ticket.write_text(TICKET.format(status="done"))  # what /pm-complete does in the worktree
    git(worktree, "add", "-A")
    git(worktree, "commit", "-q", "-m", "code")
    before = git(repo, "rev-list", "--count", "main")

    result = run(repo, "merge", "F-0001")

    assert result.returncode == 0, result.stderr
    assert int(git(repo, "rev-list", "--count", "main")) == int(before) + 1
    assert git(repo, "log", "-1", "--format=%s", "main") == "F-0001: Parse input"
    assert (repo / "parser.py").exists()
    assert "status: done" in (repo / "product" / "tickets" / "F-0001-parse-input.md").read_text()
    assert not (repo / "product" / "implementations" / "F-0001.md").exists()
    assert not worktree.exists()
    assert git(repo, "branch", "--list", "dev/F-0001-1") == ""


def test_merge_refuses_until_the_product_ticket_is_done(repo):
    worktree = started(repo)
    set_status(worktree, "product_verified")

    result = run(repo, "merge", "F-0001")

    assert result.returncode == 1
    assert "F-0001 is in_progress, not done" in result.stderr
    assert worktree.exists()


def test_send_back_commits_the_clarifying_ticket_on_main_and_keeps_the_worktree(repo):
    worktree = started(repo)
    ticket = worktree / "product" / "tickets" / "F-0001-parse-input.md"
    ticket.write_text(TICKET.format(status="clarifying") + "\n## Open questions\n\n- which formats?\n")
    (worktree / "product" / "implementations" / "F-0001.md").unlink()  # what /dev-design unclear does

    result = run(repo, "send-back", "F-0001")

    assert result.returncode == 0, result.stderr
    main_ticket = (repo / "product" / "tickets" / "F-0001-parse-input.md").read_text()
    assert "status: clarifying" in main_ticket
    assert "which formats?" in main_ticket
    assert git(repo, "log", "-1", "--format=%s", "main") == "F-0001: back to clarifying"
    assert worktree.exists()
    assert git(repo, "branch", "--list", "dev/F-0001-1") != ""
