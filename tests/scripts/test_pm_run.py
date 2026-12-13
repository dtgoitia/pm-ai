"""pm_run.py: each PM skill run writes in its own worktree and branch, squashed into the main branch when it ends
(F-0025).

  open <skill> [<ID>]  create .worktrees/pm-<skill>-<n>/ on pm/<skill>-<n> and record the run's skill and ticket
  ticket <ID>          record the ticket of the run the current worktree belongs to
  list                 every PM worktree with its ticket, skill, path and branch
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
SCRIPT = SCRIPTS / "pm_run.py"


def ticket_text(ticket_id: str, title: str, status: str = "idea", body: str = "", **fields: str) -> str:
    extra = "".join(f"{k}: {v}\n" for k, v in fields.items())
    return f"---\nid: {ticket_id}\ntitle: {title}\ntype: feature\nstatus: {status}\n{extra}---\n\n{body}"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    (repo / "product" / "tickets" / "F-0001-parse-input.md").write_text(ticket_text("F-0001", "Parse input"))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    return repo


def run(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False, cwd=cwd)


def ok(cwd: Path, *args: str) -> dict:
    result = run(cwd, *args)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def opened(repo: Path, skill: str, *ticket: str) -> Path:
    return Path(ok(repo, "open", skill, *ticket)["worktree"])


def main_status(repo: Path) -> str:
    return git(repo, "status", "--porcelain", "--untracked-files=all")


# --- open, ticket, list -------------------------------------------------------------------------------------------


def test_F_0025_1_main_stays_clean_while_a_run_writes(repo):
    result = ok(repo, "open", "capture")
    worktree = Path(result["worktree"])

    assert worktree == repo / ".worktrees" / "pm-capture-1"
    assert result["branch"] == "pm/capture-1"
    assert git(worktree, "branch", "--show-current") == "pm/capture-1"
    assert main_status(repo) == ""

    (worktree / "product" / "tickets" / "F-0002-new-idea.md").write_text(ticket_text("F-0002", "New idea"))
    (worktree / "product" / "tickets" / "F-0001-parse-input.md").write_text(ticket_text("F-0001", "Parse input",
                                                                                         status="clarifying"))

    assert main_status(repo) == ""
    assert "status: idea" in (repo / "product" / "tickets" / "F-0001-parse-input.md").read_text()


def test_F_0025_1_each_run_gets_its_own_worktree(repo):
    first = opened(repo, "refine", "F-0001")
    second = opened(repo, "pm-capture")

    assert first == repo / ".worktrees" / "pm-refine-1"
    assert second == repo / ".worktrees" / "pm-capture-2"
    assert main_status(repo) == ""


def test_F_0025_4_list_shows_every_run_with_its_ticket_skill_and_path(repo):
    refine = opened(repo, "refine", "F-0001")
    capture = opened(repo, "capture")

    runs = ok(repo, "list")

    assert [(r["ticket"], r["skill"], Path(r["worktree"]), r["branch"]) for r in runs] == [
        ("F-0001", "refine", refine, "pm/refine-1"),
        (None, "capture", capture, "pm/capture-2"),
    ]
    assert all(r["created_at"] for r in runs)


def test_F_0025_4_ticket_records_the_ticket_of_a_capture(repo):
    capture = opened(repo, "capture")

    ok(capture, "ticket", "F-0002")

    assert [(r["ticket"], r["skill"]) for r in ok(repo, "list")] == [("F-0002", "capture")]


def test_list_is_empty_without_runs(repo):
    assert ok(repo, "list") == []


def test_open_refuses_an_unknown_skill(repo):
    result = run(repo, "open", "deploy")

    assert result.returncode != 0
    assert not (repo / ".worktrees").exists()


# --- close ---------------------------------------------------------------------------------------------------------

REPO = Path(__file__).resolve().parents[2]
REFINE = REPO / "skills" / "pm-refine" / "scripts" / "refine_ticket.py"
WORKTREE = SCRIPTS / "worktree.py"


def commits(repo: Path) -> list[str]:
    return git(repo, "log", "--format=%s", "main").splitlines()


def branches(repo: Path) -> list[str]:
    return git(repo, "branch", "--list", "--format=%(refname:short)").split()


def write(worktree: Path, name: str, text: str) -> Path:
    path = worktree / "product" / "tickets" / name
    path.write_text(text)
    return path


def test_F_0025_2_close_squashes_the_run_into_one_commit_and_removes_it(repo):
    run_tree = opened(repo, "refine", "F-0001")
    write(run_tree, "F-0001-parse-input.md", ticket_text("F-0001", "Parse input", status="clarifying"))
    write(run_tree, "F-0002-new-idea.md", ticket_text("F-0002", "New idea"))
    before = commits(repo)

    result = ok(run_tree, "close")

    assert commits(repo) == ["F-0001 pm: refine", *before]
    assert git(repo, "rev-parse", "--short", "main") == result["commit"]
    assert set(git(repo, "show", "--name-only", "--format=", "main").splitlines()) == {
        "product/tickets/F-0001-parse-input.md", "product/tickets/F-0002-new-idea.md"}
    assert "status: clarifying" in (repo / "product" / "tickets" / "F-0001-parse-input.md").read_text()
    assert not run_tree.exists()
    assert branches(repo) == ["main"]
    assert result["removed_worktree"] == str(run_tree)
    assert result["deleted_branch"] == "pm/refine-1"


def test_F_0025_2_close_takes_a_message(repo):
    run_tree = opened(repo, "capture")
    write(run_tree, "F-0002-new-idea.md", ticket_text("F-0002", "New idea"))

    ok(run_tree, "close", "--message", "F-0002 pm: capture idea")

    assert commits(repo)[0] == "F-0002 pm: capture idea"


def test_F_0025_2_a_run_without_changes_adds_no_commit(repo):
    run_tree = opened(repo, "capture")
    before = commits(repo)

    result = ok(run_tree, "close")

    assert result["commit"] is None
    assert commits(repo) == before
    assert not run_tree.exists()
    assert branches(repo) == ["main"]


def test_F_0025_1_main_is_clean_after_close(repo):
    run_tree = opened(repo, "capture")
    write(run_tree, "F-0002-new-idea.md", ticket_text("F-0002", "New idea"))

    ok(run_tree, "close")

    assert main_status(repo) == ""


def test_F_0025_3_a_run_stopped_partway_merges_the_ticket_clarifying_and_resumes(repo):
    run_tree = opened(repo, "refine", "F-0001")
    questions = "## Open questions\n\n- Which formats?\n"
    write(run_tree, "F-0001-parse-input.md", ticket_text("F-0001", "Parse input", status="clarifying", body=questions))

    ok(run_tree, "close")

    text = (repo / "product" / "tickets" / "F-0001-parse-input.md").read_text()
    assert "status: clarifying" in text and "- Which formats?" in text
    resumed = subprocess.run([sys.executable, str(REFINE), "start", "F-0001"], capture_output=True, text=True,
                             check=False, cwd=repo)
    assert resumed.returncode == 0, resumed.stderr
    assert "already clarifying" in resumed.stdout


def test_F_0025_7_dev_implement_merges_while_a_run_is_in_progress(repo):
    write(repo, "F-0003-export.md", ticket_text("F-0003", "Export", status="in_progress"))
    started = subprocess.run([sys.executable, str(WORKTREE), "start", "F-0003"], capture_output=True, text=True,
                             check=False, cwd=repo)
    assert started.returncode == 0, started.stderr
    implementation = Path(json.loads(started.stdout)["worktree"])
    write(implementation, "F-0003-export.md", ticket_text("F-0003", "Export", status="done"))
    git(implementation, "commit", "-q", "-am", "work")
    # a PM run in progress: an existing ticket edited and a new one created, neither committed yet
    run_tree = opened(repo, "capture")
    write(run_tree, "F-0001-parse-input.md", ticket_text("F-0001", "Parse input", status="clarifying"))
    write(run_tree, "F-0004-new-idea.md", ticket_text("F-0004", "New idea"))

    merged = subprocess.run([sys.executable, str(WORKTREE), "merge", "F-0003"], capture_output=True, text=True,
                            check=False, cwd=repo)

    assert merged.returncode == 0, merged.stderr
    assert commits(repo)[0] == "F-0003: Export"
    ok(run_tree, "close")
    assert commits(repo)[:2] == ["pm: capture", "F-0003: Export"]
    assert "status: done" in (repo / "product" / "tickets" / "F-0003-export.md").read_text()
    assert "status: clarifying" in (repo / "product" / "tickets" / "F-0001-parse-input.md").read_text()
    assert (repo / "product" / "tickets" / "F-0004-new-idea.md").exists()
    assert main_status(repo) == ""


def test_close_refuses_on_a_conflict_and_keeps_the_run(repo):
    run_tree = opened(repo, "refine", "F-0001")
    write(run_tree, "F-0001-parse-input.md", ticket_text("F-0001", "Parse input", status="clarifying"))
    write(repo, "F-0001-parse-input.md", ticket_text("F-0001", "Parse input", status="ready"))
    git(repo, "commit", "-q", "-am", "ready elsewhere")
    before = commits(repo)

    result = run(run_tree, "close")

    assert result.returncode == 1
    assert "conflict" in result.stderr
    assert commits(repo) == before
    assert run_tree.is_dir() and "pm/refine-1" in branches(repo)
    assert git(run_tree, "status", "--porcelain") == ""


def test_close_refuses_when_main_has_uncommitted_changes(repo):
    run_tree = opened(repo, "capture")
    write(run_tree, "F-0002-new-idea.md", ticket_text("F-0002", "New idea"))
    write(repo, "F-0001-parse-input.md", ticket_text("F-0001", "Parse input", status="clarifying"))
    before = commits(repo)

    result = run(run_tree, "close")

    assert result.returncode == 1
    assert "uncommitted" in result.stderr
    assert commits(repo) == before
    assert run_tree.is_dir()


def test_close_refuses_outside_a_pm_worktree(repo):
    result = run(repo, "close")

    assert result.returncode == 1


# --- resume --------------------------------------------------------------------------------------------------------


def test_F_0025_5_open_resumes_a_leftover_run_on_the_same_ticket(repo):
    leftover = opened(repo, "refine", "F-0001")
    edited = write(leftover, "F-0001-parse-input.md", ticket_text("F-0001", "Parse input", status="clarifying"))

    result = ok(repo, "open", "refine", "F-0001")

    assert Path(result["worktree"]) == leftover
    assert result["branch"] == "pm/refine-1"
    assert result["resumed"] is True
    assert "status: clarifying" in edited.read_text()
    assert branches(repo) == ["main", "pm/refine-1"]


def test_F_0025_5_another_skill_on_the_same_ticket_resumes_too(repo):
    leftover = opened(repo, "refine", "F-0001")

    result = ok(repo, "open", "complete", "F-0001")

    assert Path(result["worktree"]) == leftover
    assert result["resumed"] is True


def test_open_without_a_ticket_never_resumes(repo):
    first = opened(repo, "capture")

    second = opened(repo, "capture")

    assert second != first


# --- nested runs ---------------------------------------------------------------------------------------------------


def implementation_worktree(repo: Path) -> Path:
    write(repo, "F-0003-export.md", ticket_text("F-0003", "Export", status="in_progress"))
    started = subprocess.run([sys.executable, str(WORKTREE), "start", "F-0003"], capture_output=True, text=True,
                             check=False, cwd=repo)
    assert started.returncode == 0, started.stderr
    return Path(json.loads(started.stdout)["worktree"])


def test_F_0025_8_open_and_close_are_no_ops_in_an_implementation_worktree(repo):
    implementation = implementation_worktree(repo)
    before = (commits(repo), branches(repo))

    opened_result = ok(implementation, "open", "complete", "F-0003")
    write(implementation, "F-0003-export.md", ticket_text("F-0003", "Export", status="done"))
    closed_result = ok(implementation, "close")

    assert opened_result["nested"] is True and Path(opened_result["worktree"]) == implementation
    assert closed_result["nested"] is True
    assert (commits(repo), branches(repo)) == before
    assert not list((repo / ".worktrees").glob("pm-*"))
    assert ok(repo, "list") == []
    assert git(implementation, "status", "--porcelain") == "M product/tickets/F-0003-export.md"


def test_F_0025_8_open_inside_a_pm_worktree_is_nested(repo):
    outer = opened(repo, "deprecate", "F-0001")

    result = ok(outer, "open", "capture")

    assert result["nested"] is True and Path(result["worktree"]) == outer
    assert [r["branch"] for r in ok(repo, "list")] == ["pm/deprecate-1"]


# --- colliding IDs -------------------------------------------------------------------------------------------------


def ids(repo: Path) -> list[str]:
    found = []
    for path in sorted((repo / "product").rglob("*.md")):
        for line in path.read_text().splitlines():
            if line.startswith("id: "):
                found.append(line.removeprefix("id: "))
                break
    return found


def test_F_0025_6_a_new_ticket_whose_id_was_taken_on_main_gets_the_next_free_one(repo):
    run_tree = opened(repo, "capture")
    write(run_tree, "F-0002-new-idea.md",
          ticket_text("F-0002", "New idea", body="## Acceptance criteria\n\n- [ ] F-0002-1: works\n",
                      related_to="[F-0001]"))
    write(run_tree, "F-0001-parse-input.md",
          ticket_text("F-0001", "Parse input", related_to="[F-0002]", body="Needs F-0002-1 first.\n"))
    ok(run_tree, "ticket", "F-0002")
    # meanwhile, another run took F-0002 on the main branch
    other = ticket_text("F-0002", "Other idea", body="F-0002 stays.\n")
    write(repo, "F-0002-other-idea.md", other)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "F-0002 pm: capture")

    result = ok(run_tree, "close")

    tickets = repo / "product" / "tickets"
    assert result["renumbered"] == [{"from": "F-0002", "to": "F-0003", "path": "product/tickets/F-0003-new-idea.md"}]
    assert (tickets / "F-0002-other-idea.md").read_text() == other
    assert not (tickets / "F-0002-new-idea.md").exists()
    renamed = (tickets / "F-0003-new-idea.md").read_text()
    assert "id: F-0003\n" in renamed and "- [ ] F-0003-1: works" in renamed and "related_to: [F-0001]" in renamed
    edited = (tickets / "F-0001-parse-input.md").read_text()
    assert "related_to: [F-0003]" in edited and "Needs F-0003-1 first." in edited
    assert sorted(ids(repo)) == ["F-0001", "F-0002", "F-0003"]
    assert main_status(repo) == ""


def test_F_0025_6_a_new_decision_whose_id_was_taken_on_main_is_renumbered_too(repo):
    def decision(root: Path, name: str, decision_id: str) -> Path:
        (root / "product" / "decisions" / "pdrs").mkdir(parents=True, exist_ok=True)
        path = root / "product" / "decisions" / "pdrs" / name
        path.write_text(f"---\nid: {decision_id}\ntitle: {name}\nquestion: Q-0001\n---\n\nbody\n")
        return path

    run_tree = opened(repo, "complete", "Q-0001")
    decision(run_tree, "PDR-0001-ship-it.md", "PDR-0001")
    decision(repo, "PDR-0001-wait.md", "PDR-0001")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "PDR-0001")

    result = ok(run_tree, "close")

    assert [(r["from"], r["to"]) for r in result["renumbered"]] == [("PDR-0001", "PDR-0002")]
    assert "id: PDR-0002" in (repo / "product" / "decisions" / "pdrs" / "PDR-0002-ship-it.md").read_text()


def test_ids_free_on_main_are_kept(repo):
    run_tree = opened(repo, "capture")
    write(run_tree, "F-0002-new-idea.md", ticket_text("F-0002", "New idea"))

    result = ok(run_tree, "close")

    assert result["renumbered"] == []
    assert (repo / "product" / "tickets" / "F-0002-new-idea.md").exists()
