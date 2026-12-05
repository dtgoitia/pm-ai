"""Acceptance criteria of a ticket and their IDs (PDR-0008).

A criterion is a top-level checkbox item (`- [ ] …` or `- [x] …`) in the
ticket's `## Acceptance criteria` section. In feature and technical tickets
its ID comes right after the checkbox: `- [ ] F-0012-1: <criterion>`.
"""

import re
from dataclasses import dataclass

NUMBERED_TYPES = ("feature", "technical")
ITEM_RE = re.compile(r"^([-*+] \[[ xX]\] )(?:([A-Z]-\d{4,})-(\d+): )?(.*)$")
HEADING_RE = re.compile(r"^#{1,2} ")


@dataclass
class Criterion:
    line: int  # index into the file's lines
    prefix: str | None  # ticket ID part of the criterion ID, e.g. "F-0012"
    number: int | None
    text: str

    @property
    def id(self) -> str | None:
        return f"{self.prefix}-{self.number}" if self.prefix else None


def find_criteria(lines: list[str]) -> list[Criterion]:
    """The criteria in the `## Acceptance criteria` section, skipping the frontmatter and HTML comments."""
    criteria = []
    in_section = in_comment = False
    start = 0
    if lines and lines[0].strip() == "---":
        start = next((i + 1 for i in range(1, len(lines)) if lines[i].strip() == "---"), len(lines))
    for i in range(start, len(lines)):
        line = lines[i].rstrip("\r\n")
        if in_comment:
            in_comment = "-->" not in line
            continue
        if line.lstrip().startswith("<!--"):
            in_comment = "-->" not in line
            continue
        if HEADING_RE.match(line):
            in_section = line[3:].strip().lower() == "acceptance criteria" and line.startswith("## ")
            continue
        if in_section and (m := ITEM_RE.match(line)):
            criteria.append(Criterion(i, m.group(2), int(m.group(3)) if m.group(3) else None, m.group(4)))
    return criteria


def number_criteria(text: str, ticket_id: str) -> tuple[str, int]:
    """Give every criterion without an ID the next one; return the new text and how many were numbered.

    The next number is the highest number already used with this ticket's
    prefix + 1, so existing IDs never change.
    """
    lines = text.splitlines(keepends=True)
    criteria = find_criteria(lines)
    highest = max((c.number for c in criteria if c.prefix == ticket_id and c.number is not None), default=0)
    numbered = 0
    for criterion in criteria:
        if criterion.prefix is not None:
            continue
        highest += 1
        numbered += 1
        line = lines[criterion.line]
        m = ITEM_RE.match(line.rstrip("\r\n"))
        newline = line[len(line.rstrip("\r\n")):]
        lines[criterion.line] = f"{m.group(1)}{ticket_id}-{highest}: {m.group(4)}{newline}"
    return "".join(lines), numbered
