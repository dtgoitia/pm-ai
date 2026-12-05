"""pm_implementations: read and change implementation tickets."""

import pytest
from pm_implementations import (
    TRANSITIONS,
    Refused,
    append_tasks,
    move,
    read_status,
    section,
    tasks,
)

TICKET = """---
product_ticket: F-0001
status: tasking_up
implementation_verification_failures: 0
product_verification_failures: 0
---

# Implementation of F-0001

## Proposed implementation

Target state.

## Tasks

<!-- a numbered checklist -->

## Implementation verification notes

## Product verification notes
"""


def test_every_status_has_its_transitions():
    assert set(TRANSITIONS) == {
        "designing_implementation", "implementation_designed", "tasking_up", "tasked_up", "coding", "coded",
        "verifying_implementation", "implementation_verified", "verifying_product", "product_verified",
    }
    assert TRANSITIONS["tasking_up"] == ("tasked_up",)
    assert TRANSITIONS["implementation_verified"] == ("verifying_product", "tasking_up")
    assert TRANSITIONS["product_verified"] == ("designing_implementation",)


def test_move_follows_an_allowed_transition(tmp_path):
    path = tmp_path / "F-0001.md"
    path.write_text(TICKET, encoding="utf-8")

    move(path, "tasking_up", "tasked_up")

    assert read_status(path) == "tasked_up"
    assert path.read_text(encoding="utf-8") == TICKET.replace("status: tasking_up", "status: tasked_up")


def test_move_refuses_a_transition_that_isnt_allowed(tmp_path):
    path = tmp_path / "F-0001.md"
    path.write_text(TICKET, encoding="utf-8")

    with pytest.raises(Refused, match="tasking_up -> coding"):
        move(path, "tasking_up", "coding")
    assert read_status(path) == "tasking_up"


def test_move_refuses_when_the_ticket_is_at_another_status(tmp_path):
    path = tmp_path / "F-0001.md"
    path.write_text(TICKET.replace("status: tasking_up", "status: coding"), encoding="utf-8")

    with pytest.raises(Refused, match="is coding, not tasking_up"):
        move(path, "tasking_up", "tasked_up")


def test_section_returns_the_content_without_comments():
    text = TICKET.replace("## Implementation verification notes\n", "## Implementation verification notes\n\n- bug\n")

    assert section(text, "Implementation verification notes") == "- bug"
    assert section(text, "Tasks") == ""
    assert section(text, "Missing") == ""


def test_append_tasks_numbers_from_one():
    text, numbers = append_tasks(TICKET, ["first", "second"])

    assert numbers == [1, 2]
    assert section(text, "Tasks") == "- [ ] 1. first\n- [ ] 2. second"
    assert "## Implementation verification notes" in text.split("- [ ] 2. second", 1)[1]
    assert text.replace("- [ ] 1. first\n- [ ] 2. second\n\n", "") == TICKET


def test_append_tasks_continues_from_the_highest_number_and_keeps_existing_tasks():
    existing = TICKET.replace("<!-- a numbered checklist -->\n",
                              "<!-- a numbered checklist -->\n\n- [x] 1. done\n- [x] 3. also done\n")

    text, numbers = append_tasks(existing, ["fix"])

    assert numbers == [4]
    assert [(t.number, t.done, t.text) for t in tasks(text)] == [(1, True, "done"), (3, True, "also done"),
                                                                 (4, False, "fix")]
    assert section(text, "Proposed implementation") == "Target state."


def test_append_tasks_refuses_empty_tasks():
    with pytest.raises(Refused, match="no tasks"):
        append_tasks(TICKET, ["  "])
