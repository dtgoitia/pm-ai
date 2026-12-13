"""README.md documents bug tickets and /dev-debug.

Criteria:
  F-0023-11: README.md lists /dev-debug among the development skills, and updates the entries of
             /pm-capture, /pm-status, /pm-deprecate, /pm-lint and /dev-implement.
  F-0023-12: README.md documents the bug ticket in Types, Lifecycle (sections, statuses), the
             lifecycle diagram, and Frontmatter possible values.
"""

import re
from pathlib import Path

README = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")


def section(heading: str) -> str:
    """The text under a Markdown heading (any level), up to the next heading of the same or a higher level."""
    m = re.search(rf"^(#+) {re.escape(heading)}\n", README, re.MULTILINE)
    assert m, f"no `{heading}` heading in README.md"
    level = len(m.group(1))
    rest = README[m.end():]
    end = re.search(rf"^#{{1,{level}}} ", rest, re.MULTILINE)
    return rest[:end.start()] if end else rest


def skill_entry(name: str) -> str:
    """The README's bullet for a skill, with its sub-bullets."""
    m = re.search(rf"^- \[`{name}`\]\(\./skills/{name}/\):.*(?:\n  .*)*", README, re.MULTILINE)
    assert m, f"no README entry for {name}"
    return m.group(0)


def test_F_0023_11_dev_debug_is_listed_with_the_development_skills():
    entry = skill_entry("dev-debug")
    skills = section("Skills")
    assert skills.index("Development skills") < skills.index("[`dev-debug`]")
    assert "`reported`" in entry and "`understood`" in entry
    assert "Findings" in entry
    assert "related_to" in entry


def test_F_0023_11_pm_capture_entry_mentions_bugs():
    entry = skill_entry("pm-capture")
    assert "bug" in entry and "B-nnnn" in entry and "`reported`" in entry


def test_F_0023_11_pm_status_entry_mentions_bugs():
    entry = skill_entry("pm-status")
    assert "To debug" in entry and "`reported`" in entry and "`debugging`" in entry


def test_F_0023_11_pm_deprecate_entry_mentions_bugs():
    assert "bug" in skill_entry("pm-deprecate")


def test_F_0023_11_pm_lint_entry_mentions_bugs():
    entry = skill_entry("pm-lint")
    assert "`B`" in entry and "bug" in entry


def test_F_0023_11_dev_implement_entry_never_picks_bugs():
    assert "bug" in skill_entry("dev-implement")


def test_F_0023_12_bug_type():
    types = section("Types")
    assert re.search(r"^- bug:", types, re.MULTILINE)
    assert "related_to" in types


def test_F_0023_12_bug_lifecycle():
    lifecycle = section("Bug ticket lifecycle")
    for status in ("reported", "debugging", "understood", "deprecated"):
        assert f"`{status}`" in lifecycle
    for name in ("Steps to reproduce", "Expected vs. actual behaviour", "Findings"):
        assert name in lifecycle


def test_F_0023_12_bug_lifecycle_diagram():
    lifecycle = section("Bug ticket lifecycle")
    diagram = re.search(r"```mermaid\n(.*?)```", lifecycle, re.DOTALL)
    assert diagram, "no mermaid diagram in the bug ticket lifecycle"
    text = diagram.group(1)
    for state in ("reported", "debugging", "understood", "deprecated"):
        assert state in text
    for skill in ("/pm-capture", "/dev-debug", "/pm-deprecate"):
        assert skill in text


def test_F_0023_12_frontmatter_values():
    values = section("Frontmatter possible values")
    assert re.search(r"^- `type`:.*\bbug\b", values, re.MULTILINE)
    status = re.search(r"^- `status`:.*$", values, re.MULTILINE).group(0)
    for value in ("reported", "debugging", "understood"):
        assert value in status
