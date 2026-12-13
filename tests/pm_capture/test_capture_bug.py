"""pm-capture captures bugs as `B-nnnn` tickets from their own template.

Criteria:
  F-0023-1: `/pm-capture` offers `bug` as a type and creates a `B-nnnn` ticket with status `reported`.
  F-0023-2: a new bug ticket has these sections: Steps to reproduce, Expected vs. actual behaviour,
            Findings, Open questions, Notes / history; no Problem, Proposed behaviour or
            Acceptance criteria section.
"""

import re
import sys

from conftest import SKILL_DIR

sys.path.insert(0, str(SKILL_DIR.parents[1] / "scripts"))
from pm_tickets import parse_frontmatter  # noqa: E402

TEMPLATE = SKILL_DIR / "templates" / "bug.md"


def test_F_0023_1_next_id_for_a_bug(run):
    result = run("next_id.py", "bug", "--title", "Crash on save")

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["B-0001", "B-0001-crash-on-save.md"]


def test_F_0023_1_bug_numbers_are_their_own(run, write_ticket):
    write_ticket("F-0007-x.md", id="F-0007")
    write_ticket("B-0002-y.md", id="B-0002")

    result = run("next_id.py", "bug")

    assert result.stdout.splitlines() == ["B-0003"]


def test_F_0023_1_bug_template_is_reported():
    fm = parse_frontmatter(TEMPLATE.read_text(encoding="utf-8"))

    assert fm["type"] == "bug"
    assert fm["status"] == "reported"


def test_F_0023_1_skill_offers_bug():
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")

    assert re.search(r"^\| `bug` +\| `B` ", text, re.MULTILINE)
    assert "templates/bug.md" in text
    assert "`reported`" in text


def test_F_0023_2_bug_template_sections():
    headings = re.findall(r"^## (.+)$", TEMPLATE.read_text(encoding="utf-8"), re.MULTILINE)

    assert headings == ["Steps to reproduce", "Expected vs. actual behaviour", "Findings", "Open questions",
                        "Notes / history"]


def test_F_0023_2_bug_template_has_ticket_frontmatter():
    ticket = parse_frontmatter((SKILL_DIR / "templates" / "ticket.md").read_text(encoding="utf-8"))
    bug = parse_frontmatter(TEMPLATE.read_text(encoding="utf-8"))

    assert list(bug) == list(ticket)
