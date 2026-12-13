"""Skills installed as symlinks must work however the agent resolves their paths.

Claude Code hands a skill its base directory as the symlink path
(`~/.claude/skills/<name>`). `<skill-base-dir>/../..` from there reaches this
repository only if `..` is resolved physically; an agent that normalizes the
path as text lands in `~/.claude/`. So every path a SKILL.md gives must
exist under both readings, and the wrappers that reach the shared `scripts/`
must run from the symlinked location.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from pm_tickets import parse_frontmatter

SKILLS = sorted(p for p in (REPO / "skills").iterdir() if (p / "SKILL.md").is_file())
PATH_RE = re.compile(r"<skill-base-dir>(/[^\s`\"']+)")


@pytest.fixture
def installed(tmp_path: Path) -> Path:
    """A `skills/` directory with every skill symlinked into it, as install.sh does."""
    skills = tmp_path / "home" / ".claude" / "skills"
    skills.mkdir(parents=True)
    for skill in SKILLS:
        (skills / skill.name).symlink_to(skill, target_is_directory=True)
    return skills


def skill_paths() -> list[tuple[str, str]]:
    return [
        (skill.name, match)
        for skill in SKILLS
        for match in PATH_RE.findall((skill / "SKILL.md").read_text(encoding="utf-8"))
    ]


@pytest.mark.parametrize(("skill", "rel"), skill_paths())
def test_skill_md_paths_exist_when_normalized_as_text(installed, skill, rel):
    path = str(installed / skill) + rel

    assert os.path.exists(path), f"{skill}: {path} does not exist"
    assert os.path.exists(os.path.normpath(path)), (
        f"{skill}: <skill-base-dir>{rel} escapes the installed skills directory; "
        "point SKILL.md at a wrapper inside the skill instead"
    )


def run_installed(installed: Path, product: Path, skill: str, script: str, *args: str):
    return subprocess.run(
        [sys.executable, str(installed / skill / "scripts" / script), "--product-dir", str(product), *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=installed.parent,
    )


def ticket(write_ticket, ticket_id, status, **fields):
    return write_ticket(f"{ticket_id}-x.md", id=ticket_id, title=ticket_id, type="feature", status=status, **fields)


def test_relate_wrapper_runs_from_symlinked_skill(installed, product, write_ticket):
    a = ticket(write_ticket, "F-0001", "clarifying")
    b = ticket(write_ticket, "F-0002", "clarifying")

    result = run_installed(installed, product, "pm-refine", "relate.py", "add", "F-0001", "blocks", "F-0002")

    assert result.returncode == 0, result.stderr
    assert parse_frontmatter(a.read_text())["blocks"] == ["F-0002"]
    assert parse_frontmatter(b.read_text())["blocked_by"] == ["F-0001"]


@pytest.mark.parametrize("skill", ["pm-lint", "pm-semantic-lint"])
def test_sync_ready_status_wrapper_runs_from_symlinked_skill(installed, product, write_ticket, skill):
    ticket(write_ticket, "F-0001", "clarifying", blocks=["F-0002"])
    blocked = ticket(write_ticket, "F-0002", "ready", blocked_by=["F-0001"])

    result = run_installed(installed, product, skill, "sync_ready_status.py")

    assert result.returncode == 0, result.stderr
    assert parse_frontmatter(blocked.read_text())["status"] == "ready_but_blocked"


@pytest.mark.parametrize("skill", ["pm-refine", "pm-capture"])
def test_number_criteria_wrapper_runs_from_symlinked_skill(installed, product, write_ticket, skill):
    path = write_ticket("F-0001-x.md", "---\nid: F-0001\ntitle: x\ntype: feature\nstatus: idea\n---\n\n"
                                       "## Acceptance criteria\n\n- [ ] a\n")

    result = run_installed(installed, product, skill, "number_criteria.py", "F-0001")

    assert result.returncode == 0, result.stderr
    assert "- [ ] F-0001-1: a" in path.read_text()


def test_task_up_runs_from_symlinked_skill(installed, product, write_ticket):
    ticket(write_ticket, "F-0001", "in_progress")
    (product / "implementations").mkdir()
    (product / "implementations" / "F-0001.md").write_text(
        "---\nproduct_ticket: F-0001\nstatus: tasking_up\n---\n\n## Tasks\n", encoding="utf-8")

    result = run_installed(installed, product, "dev-task-up", "task_up.py", "check", "F-0001")

    assert result.returncode == 0, result.stderr


def test_design_runs_from_symlinked_skill(installed, product, write_ticket):
    ticket(write_ticket, "F-0001", "in_progress")
    (product / "implementations").mkdir()
    (product / "implementations" / "F-0001.md").write_text(
        "---\nproduct_ticket: F-0001\nstatus: designing_implementation\n---\n\n## Proposed implementation\n",
        encoding="utf-8")

    result = run_installed(installed, product, "dev-design", "design.py", "check", "F-0001")

    assert result.returncode == 0, result.stderr


def test_code_runs_from_symlinked_skill(installed, product, write_ticket):
    ticket(write_ticket, "F-0001", "in_progress")
    (product / "implementations").mkdir()
    (product / "implementations" / "F-0001.md").write_text(
        "---\nproduct_ticket: F-0001\nstatus: coding\n---\n\n## Tasks\n\n- [ ] 1. a\n", encoding="utf-8")

    result = run_installed(installed, product, "dev-code", "code.py", "check", "F-0001")

    assert result.returncode == 0, result.stderr


def test_verify_implementation_runs_from_symlinked_skill(installed, product, write_ticket):
    ticket(write_ticket, "F-0001", "in_progress")
    (product / "implementations").mkdir()
    (product / "implementations" / "F-0001.md").write_text(
        "---\nproduct_ticket: F-0001\nstatus: verifying_implementation\n---\n\n## Implementation verification notes\n\n"
        "No errors found\n", encoding="utf-8")

    result = run_installed(installed, product, "dev-verify-implementation", "verify_implementation.py",
                           "finish", "F-0001")

    assert result.returncode == 0, result.stderr


def test_verify_product_runs_from_symlinked_skill(installed, product, write_ticket):
    ticket(write_ticket, "F-0001", "in_progress")
    (product / "implementations").mkdir()
    (product / "implementations" / "F-0001.md").write_text(
        "---\nproduct_ticket: F-0001\nstatus: verifying_product\n---\n\n## Product verification notes\n\n"
        "No errors found\n", encoding="utf-8")

    result = run_installed(installed, product, "dev-verify-product", "verify_product.py", "finish", "F-0001")

    assert result.returncode == 0, result.stderr


def test_worktree_wrapper_runs_from_symlinked_skill(installed, product, write_ticket):
    result = run_installed(installed, product, "dev-implement", "worktree.py", "--help")

    assert result.returncode == 0, result.stderr
    assert "worktree" in result.stdout


def test_loop_runs_from_symlinked_skill(installed, product, write_ticket):
    result = run_installed(installed, product, "dev-implement", "loop.py", "--help")

    assert result.returncode == 0, result.stderr


PM_RUN_SKILLS = ["pm-capture", "pm-refine", "pm-complete", "pm-deprecate", "dev-debug", "pm-lint", "pm-semantic-lint"]


@pytest.mark.parametrize("skill", PM_RUN_SKILLS)
def test_F_0025_8_pm_run_wrapper_runs_from_symlinked_skill(installed, tmp_path, skill):
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"], ["config", "user.name", "T"],
                 ["commit", "-q", "--allow-empty", "-m", "base"]):
        subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)

    result = subprocess.run([sys.executable, str(installed / skill / "scripts" / "pm_run.py"), "list"],
                            capture_output=True, text=True, check=False, cwd=repo)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "[]"
