"""The PM skills that write to product/ do it in a PM run of their own (F-0025).

Criterion F-0025-1: each skill's SKILL.md opens a run (`pm_run.py open`) before its first writing step, and closes
it (`pm_run.py close`) at the end, after every other script it runs; a nested run (`"nested": true`) isn't closed.
"""

import re
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "skills"

# skill -> (name passed to `open`, the text of its first writing step)
FIRST_WRITE = {
    "pm-capture": ("capture", "scripts/next_id.py"),
    "pm-refine": ("refine", "scripts/refine_ticket.py start"),
    "pm-complete": ("complete", "scripts/complete_ticket.py check"),
    "pm-deprecate": ("deprecate", "scripts/deprecate_ticket.py check"),
    "dev-debug": ("debug", "scripts/debug_ticket.py start"),
    "pm-lint": ("lint", "scripts/check_duplicates.py"),
    "pm-semantic-lint": ("semantic-lint", "**Fix with the user.**"),
}
SCRIPT_RE = re.compile(r"<skill-base-dir>/\S*scripts/(\w+\.py)")


def text(skill: str) -> str:
    return (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("skill", sorted(FIRST_WRITE))
def test_F_0025_1_skill_opens_a_run_before_its_first_writing_step(skill):
    name, first_write = FIRST_WRITE[skill]
    body = text(skill)

    opening = body.find(f"scripts/pm_run.py open {name}")

    assert opening != -1, f"{skill} never opens a run"
    assert first_write in body
    assert opening < body.index(first_write), f"{skill} writes before opening its run"


@pytest.mark.parametrize("skill", sorted(FIRST_WRITE))
def test_F_0025_1_skill_closes_its_run_at_the_end(skill):
    body = text(skill)

    closing = body.rfind("scripts/pm_run.py close")

    assert closing != -1, f"{skill} never closes its run"
    last_script = max(m.start() for m in SCRIPT_RE.finditer(body) if m.group(1) != "pm_run.py")
    assert closing > last_script, f"{skill} runs scripts after closing its run"
    assert '"nested": true' in body, f"{skill} doesn't say a nested run isn't closed"
