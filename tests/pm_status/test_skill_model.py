"""SKILL.md: pm-status declares the model it should run on.

Criterion T-0004-1: `skills/pm-status/SKILL.md` sets `model: claude-haiku-5-5`
in its frontmatter.
"""

from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills" / "pm-status" / "SKILL.md"


def frontmatter_lines() -> list[str]:
    lines = SKILL.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0] == "---", "SKILL.md has no frontmatter"
    end = lines.index("---", 1)
    return lines[1:end]


def test_T_0004_1_model_is_haiku():
    assert "model: claude-haiku-5-5" in frontmatter_lines()
