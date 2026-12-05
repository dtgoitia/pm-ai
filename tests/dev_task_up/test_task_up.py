"""task_up.py: the deterministic part of /dev-task-up.

  check <ID>    JSON: the implementation ticket, its tasks and notes; refused unless at tasking_up
  append <ID>   append the tasks given on stdin (one per line), numbered from the highest + 1
  finish <ID>   tasking_up -> tasked_up -> coding, once there is an unchecked task
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "skills" / "dev-task-up" / "scripts"

SCRIPT = "task_up.py"


@pytest.fixture
def implementation(product, write_ticket):
    write_ticket("F-0001-a.md", id="F-0001", title="a", type="feature", status="in_progress")
    (product / "implementations").mkdir()
    path = product / "implementations" / "F-0001.md"

    def write(status="tasking_up", tasks="", notes=""):
        path.write_text(
            f"---\nproduct_ticket: F-0001\nstatus: {status}\nimplementation_verification_failures: 0\n"
            f"product_verification_failures: 0\n---\n\n# Implementation of F-0001\n\n"
            f"## Proposed implementation\n\nTarget.\n\n## Tasks\n\n{tasks}\n\n"
            f"## Implementation verification notes\n\n{notes}\n\n## Product verification notes\n",
            encoding="utf-8")
        return path

    return write


def append(product, *lines: str):
    return subprocess.run([sys.executable, str(SCRIPTS_DIR / SCRIPT), "--product-dir", str(product), "append", "F-0001"],
                          input="\n".join(lines) + "\n", capture_output=True, text=True, check=False)


def status_of(path) -> str:
    return next(line for line in path.read_text().splitlines() if line.startswith("status:")).split(": ")[1]


def test_check_reports_a_first_pass(implementation, run):
    implementation()

    result = run(SCRIPT, "check", "F-0001")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["product_ticket"] == "F-0001"
    assert report["product_ticket_path"].endswith("F-0001-a.md")
    assert report["loop_back"] is False
    assert report["tasks"] == []
    assert report["next_task_number"] == 1


def test_check_reports_a_loop_back_with_its_notes(implementation, run):
    implementation(tasks="- [x] 1. a\n- [x] 2. b", notes="- check F-0001-1 fails")

    report = json.loads(run(SCRIPT, "check", "F-0001").stdout)

    assert report["loop_back"] is True
    assert report["tasks"] == [{"number": 1, "done": True, "text": "a"}, {"number": 2, "done": True, "text": "b"}]
    assert report["next_task_number"] == 3
    assert report["implementation_verification_notes"] == "- check F-0001-1 fails"


@pytest.mark.parametrize("command", ["check", "append", "finish"])
def test_refuses_any_status_but_tasking_up(implementation, product, run, command):
    path = implementation(status="coding")
    before = path.read_text()

    result = append(product, "x") if command == "append" else run(SCRIPT, command, "F-0001")

    assert result.returncode == 1
    assert "F-0001 is coding" in result.stderr
    assert path.read_text() == before


def test_missing_implementation_ticket(product, run):
    result = run(SCRIPT, "check", "F-0001")

    assert result.returncode == 2
    assert "no implementation ticket for F-0001" in result.stderr


def test_append_writes_a_numbered_checklist(implementation, product):
    path = implementation()

    result = append(product, "write the parser and its tests", "", "wire it into the CLI")

    assert result.returncode == 0, result.stderr
    assert "- [ ] 1. write the parser and its tests\n- [ ] 2. wire it into the CLI\n" in path.read_text()
    assert result.stdout.splitlines() == ["added: 1. write the parser and its tests", "added: 2. wire it into the CLI"]


def test_append_on_a_loop_back_keeps_existing_tasks_and_other_sections(implementation, product):
    path = implementation(tasks="- [x] 1. a\n- [x] 2. b", notes="- bug")
    before = path.read_text()

    assert append(product, "fix the bug").returncode == 0

    assert path.read_text() == before.replace("- [x] 2. b\n", "- [x] 2. b\n- [ ] 3. fix the bug\n")


def test_append_without_tasks_is_refused(implementation, product):
    implementation()

    result = append(product, "")

    assert result.returncode == 1
    assert "no tasks" in result.stderr


def test_finish_moves_to_coding(implementation, run):
    path = implementation(tasks="- [x] 1. a\n- [ ] 2. b")

    result = run(SCRIPT, "finish", "F-0001")

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["status: F-0001 tasking_up -> tasked_up", "status: F-0001 tasked_up -> coding"]
    assert status_of(path) == "coding"


def test_finish_refuses_without_an_unchecked_task(implementation, run):
    path = implementation(tasks="- [x] 1. a")

    result = run(SCRIPT, "finish", "F-0001")

    assert result.returncode == 1
    assert "no unchecked task" in result.stderr
    assert status_of(path) == "tasking_up"
