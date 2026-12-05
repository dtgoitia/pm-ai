"""verify_product.py: the deterministic part of /dev-verify-product.

  start <ID>         clear the Product verification notes; JSON: the criteria and the checks
  run-checks <ID>    run every check; JSON: a verdict per criterion (met, unmet, judge, uncovered)
  write-notes <ID>   replace the notes with stdin: unmet criteria or "No errors found", then the judged ones
  finish <ID>        verifying_product -> product_verified, once the notes hold an outcome
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "skills" / "dev-verify-product" / "scripts" / "verify_product.py"
CRITERIA = "- [ ] F-0001-1: parses\n- [ ] F-0001-2: rejects bad input\n- [ ] F-0001-3: reads well\n- [ ] F-0001-4: forgotten"
CHECKS = ("- F-0001-1: `echo noisy`\n- F-0001-2: `true`\n- F-0001-2: `exit 1`\n"
          "- F-0001-3: not deterministically checkable: wording")
JUDGED = "Judged rather than checked:\n\n- F-0001-3: met: the wording matches"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    repo = tmp_path / "project"
    (repo / "product" / "tickets").mkdir(parents=True)
    (repo / "product" / "implementations").mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / "product" / "tickets" / "F-0001-a.md").write_text(
        f"---\nid: F-0001\ntitle: a\ntype: feature\nstatus: in_progress\n---\n\n## Acceptance criteria\n\n{CRITERIA}\n",
        encoding="utf-8")
    return repo


@pytest.fixture
def implementation(repo: Path):
    path = repo / "product" / "implementations" / "F-0001.md"

    def write(status="verifying_product", notes=""):
        path.write_text(
            f"---\nproduct_ticket: F-0001\nstatus: {status}\nimplementation_verification_failures: 0\n"
            f"product_verification_failures: 0\n---\n\n# Implementation of F-0001\n\n"
            f"## Proposed implementation\n\nA parser.\n\n### Checks\n\n{CHECKS}\n\n## Tasks\n\n- [x] 1. parser\n\n"
            f"## Implementation verification notes\n\nNo errors found\n\n## Product verification notes\n\n{notes}\n",
            encoding="utf-8")
        return path

    return write


def run(repo: Path, *args: str, stdin: str = ""):
    return subprocess.run([sys.executable, str(SCRIPT), "--product-dir", str(repo / "product"), *args],
                          input=stdin, capture_output=True, text=True, check=False)


def notes_of(path: Path) -> str:
    return path.read_text().split("## Product verification notes\n", 1)[1].strip()


def status_of(path: Path) -> str:
    return next(line for line in path.read_text().splitlines() if line.startswith("status:")).split(": ")[1]


def test_start_reports_criteria_and_checks_and_clears_old_notes(repo, implementation):
    path = implementation(notes="- F-0001-1: stale")

    result = run(repo, "start", "F-0001")

    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert [c["id"] for c in report["criteria"]] == ["F-0001-1", "F-0001-2", "F-0001-3", "F-0001-4"]
    assert len(report["checks"]) == 4
    assert notes_of(path) == ""


@pytest.mark.parametrize("command", ["start", "run-checks", "write-notes", "finish"])
def test_refuses_any_status_but_verifying_product(repo, implementation, command):
    path = implementation(status="implementation_verified", notes="No errors found")
    before = path.read_text()

    result = run(repo, command, "F-0001", stdin="No errors found\n")

    assert result.returncode == 1
    assert "F-0001 is implementation_verified" in result.stderr
    assert path.read_text() == before


def test_run_checks_gives_a_verdict_per_criterion(repo, implementation):
    implementation()

    result = run(repo, "run-checks", "F-0001")

    assert result.returncode == 0, result.stderr
    verdicts = {c["id"]: (c["verdict"], c["failed_checks"]) for c in json.loads(result.stdout)["criteria"]}
    assert verdicts == {
        "F-0001-1": ("met", []),
        "F-0001-2": ("unmet", ["exit 1"]),
        "F-0001-3": ("judge", []),
        "F-0001-4": ("uncovered", []),
    }


def test_write_notes_records_unmet_criteria_and_judged_ones(repo, implementation):
    path = implementation()
    notes = ("- F-0001-2: `exit 1` fails: bad input is accepted\n"
             "- F-0001-4: neither checked nor marked as not deterministically checkable\n\n" + JUDGED)

    result = run(repo, "write-notes", "F-0001", stdin=notes)

    assert result.returncode == 0, result.stderr
    assert notes_of(path) == notes
    assert "## Implementation verification notes\n\nNo errors found" in path.read_text()


def test_write_notes_accepts_no_errors_found_with_judged_criteria(repo, implementation):
    path = implementation()

    assert run(repo, "write-notes", "F-0001", stdin="No errors found\n\n" + JUDGED).returncode == 0

    assert notes_of(path).startswith("No errors found\n")


@pytest.mark.parametrize("notes, message", [
    ("", "empty"),
    ("No errors found\n", "F-0001-3 isn't listed as judged"),
    ("all good\n\n" + JUDGED, "not a list item"),
    ("- parses fails\n\n" + JUDGED, "must start with the criterion ID"),
])
def test_write_notes_refuses_malformed_notes(repo, implementation, notes, message):
    path = implementation(notes="- F-0001-1: old")

    result = run(repo, "write-notes", "F-0001", stdin=notes)

    assert result.returncode == 1
    assert message in result.stderr
    assert notes_of(path) == "- F-0001-1: old"


def test_finish_moves_to_product_verified(repo, implementation):
    path = implementation(notes="No errors found\n\n" + JUDGED)

    result = run(repo, "finish", "F-0001")

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["status: F-0001 verifying_product -> product_verified"]
    assert status_of(path) == "product_verified"


def test_finish_refuses_empty_notes(repo, implementation):
    path = implementation()

    result = run(repo, "finish", "F-0001")

    assert result.returncode == 1
    assert status_of(path) == "verifying_product"
