"""code.py: the deterministic part of /dev-code.

  check <ID>                               JSON: the next task to code, its task ID and the checks
  commit-tests <ID> <n> --check <cmd>      the task's tests must fail; commit `<ID>-T<n>: tests: <task>`
  commit-code <ID> <n> [--check <cmd>]     the tests must pass; check the task off; commit `<ID>-T<n>: <task>`
  finish <ID>                              coding -> coded -> verifying_implementation, once every task is checked

All git work happens in the repository holding the product directory.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "skills" / "dev-code" / "scripts" / "code.py"
TASKS = "- [x] 1. done already\n- [ ] 2. add the parser\n- [ ] 3. document it"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    (repo / "product" / "implementations").mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    (repo / "product" / "tickets" / "F-0001-a.md").write_text(
        "---\nid: F-0001\ntitle: a\ntype: feature\nstatus: in_progress\n---\n", encoding="utf-8")
    return repo


@pytest.fixture
def implementation(repo: Path):
    path = repo / "product" / "implementations" / "F-0001.md"

    def write(status="coding", tasks=TASKS):
        path.write_text(
            f"---\nproduct_ticket: F-0001\nstatus: {status}\nimplementation_verification_failures: 0\n"
            f"product_verification_failures: 0\n---\n\n# Implementation of F-0001\n\n"
            f"## Proposed implementation\n\nParser.\n\n### Checks\n\n- F-0001-1: `true`\n\n## Tasks\n\n{tasks}\n\n"
            f"## Implementation verification notes\n\n## Product verification notes\n",
            encoding="utf-8")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "start")
        return path

    return write


def run(repo: Path, *args: str):
    return subprocess.run([sys.executable, str(SCRIPT), "--product-dir", str(repo / "product"), *args],
                          capture_output=True, text=True, check=False)


def last_commit(repo: Path) -> tuple[str, list[str]]:
    message = git(repo, "log", "-1", "--format=%s")
    files = git(repo, "show", "--name-only", "--format=", "HEAD").split()
    return message.strip(), files


def status_of(path: Path) -> str:
    return next(line for line in path.read_text().splitlines() if line.startswith("status:")).split(": ")[1]


def test_check_reports_the_first_unchecked_task(repo, implementation):
    implementation()

    result = run(repo, "check", "F-0001")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["next_task"] == {"number": 2, "id": "F-0001-T2", "text": "add the parser"}
    assert report["checks"] == [{"criterion": "F-0001-1", "command": "true", "reason": None}]


def test_check_when_every_task_is_done(repo, implementation):
    implementation(tasks="- [x] 1. a")

    assert json.loads(run(repo, "check", "F-0001").stdout)["next_task"] is None


@pytest.mark.parametrize("args", [["check", "F-0001"], ["commit-tests", "F-0001", "2", "--check", "false"],
                                  ["commit-code", "F-0001", "2"], ["finish", "F-0001"]])
def test_refuses_any_status_but_coding(repo, implementation, args):
    implementation(status="tasking_up")
    head = git(repo, "rev-parse", "HEAD")

    result = run(repo, *args)

    assert result.returncode == 1
    assert "F-0001 is tasking_up" in result.stderr
    assert git(repo, "rev-parse", "HEAD") == head


def test_commit_tests_commits_failing_tests_with_the_task_id(repo, implementation):
    path = implementation()
    (repo / "test_parser.py").write_text("def test_parse(): assert False\n")

    result = run(repo, "commit-tests", "F-0001", "2", "--check", "false")

    assert result.returncode == 0, result.stderr
    message, files = last_commit(repo)
    assert message == "F-0001-T2: tests: add the parser"
    assert files == ["test_parser.py"]
    assert "- [ ] 2. add the parser" in path.read_text()


def test_commit_tests_leaves_out_uncommitted_changes_to_the_implementation_ticket(repo, implementation):
    path = implementation()
    path.write_text(path.read_text().replace("status: coding", "status: coding  # moved"))
    (repo / "test_parser.py").write_text("def test_parse(): assert False\n")

    assert run(repo, "commit-tests", "F-0001", "2", "--check", "false").returncode == 0

    assert last_commit(repo)[1] == ["test_parser.py"]


def test_commit_tests_refuses_tests_that_already_pass(repo, implementation):
    implementation()
    (repo / "test_parser.py").write_text("def test_parse(): assert True\n")
    head = git(repo, "rev-parse", "HEAD")

    result = run(repo, "commit-tests", "F-0001", "2", "--check", "true")

    assert result.returncode == 1
    assert "already pass" in result.stderr
    assert git(repo, "rev-parse", "HEAD") == head


@pytest.mark.parametrize("exit_code", [2, 4, 5, 127])
def test_commit_tests_refuses_tests_that_did_not_run(repo, implementation, exit_code):
    implementation()
    (repo / "test_parser.py").write_text("import missing_module\n")
    head = git(repo, "rev-parse", "HEAD")

    result = run(repo, "commit-tests", "F-0001", "2", "--check", f"exit {exit_code}")

    assert result.returncode == 1
    assert f"exited {exit_code}" in result.stderr
    assert "didn't run" in result.stderr
    assert git(repo, "rev-parse", "HEAD") == head


def test_commit_code_checks_the_task_off_and_commits_with_the_task_id(repo, implementation):
    path = implementation()
    (repo / "parser.py").write_text("x = 1\n")

    result = run(repo, "commit-code", "F-0001", "2", "--check", "true")

    assert result.returncode == 0, result.stderr
    message, files = last_commit(repo)
    assert message == "F-0001-T2: add the parser"
    assert sorted(files) == ["parser.py", "product/implementations/F-0001.md"]
    assert "- [x] 2. add the parser" in path.read_text()
    assert git(repo, "status", "--porcelain") == ""


def test_commit_code_without_a_check_for_an_untestable_task(repo, implementation):
    implementation(tasks="- [x] 1. a\n- [x] 2. b\n- [ ] 3. document it")
    (repo / "README.md").write_text("docs\n")

    assert run(repo, "commit-code", "F-0001", "3").returncode == 0

    assert last_commit(repo)[0] == "F-0001-T3: document it"


def test_commit_code_refuses_failing_tests(repo, implementation):
    path = implementation()
    (repo / "parser.py").write_text("x = 1\n")
    head = git(repo, "rev-parse", "HEAD")

    result = run(repo, "commit-code", "F-0001", "2", "--check", "false")

    assert result.returncode == 1
    assert "fail" in result.stderr
    assert git(repo, "rev-parse", "HEAD") == head
    assert "- [ ] 2. add the parser" in path.read_text()


@pytest.mark.parametrize("command", ["commit-tests", "commit-code"])
def test_only_the_first_unchecked_task_can_be_committed(repo, implementation, command):
    implementation()
    (repo / "x.py").write_text("x\n")

    result = run(repo, command, "F-0001", "3", "--check", "false" if command == "commit-tests" else "true")

    assert result.returncode == 1
    assert "task 2 comes first" in result.stderr


def test_finish_moves_to_verifying_implementation(repo, implementation):
    path = implementation(tasks="- [x] 1. a\n- [x] 2. b")

    result = run(repo, "finish", "F-0001")

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["status: F-0001 coding -> coded", "status: F-0001 coded -> verifying_implementation"]
    assert status_of(path) == "verifying_implementation"


def test_finish_refuses_with_unchecked_tasks(repo, implementation):
    path = implementation()

    result = run(repo, "finish", "F-0001")

    assert result.returncode == 1
    assert "task 2 isn't done" in result.stderr
    assert status_of(path) == "coding"
