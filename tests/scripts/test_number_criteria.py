"""number_criteria.py: give every unnumbered acceptance criterion of a feature or technical ticket an ID."""

SCRIPT = "number_criteria.py"


def ticket_text(ticket_id: str, ticket_type: str, criteria: str) -> str:
    return (f"---\nid: {ticket_id}\ntitle: x\ntype: {ticket_type}\nstatus: clarifying\n---\n\n"
            f"## Problem\n\n- [ ] not a criterion\n\n## Acceptance criteria\n\n{criteria}\n\n"
            f"## Open questions\n\n- [ ] not a criterion either\n")


def criteria_of(path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    section = text.split("## Acceptance criteria\n", 1)[1].split("\n## ", 1)[0]
    return [line for line in section.splitlines() if line.strip()]


def test_numbers_unnumbered_criteria_in_order(write_ticket, run):
    path = write_ticket("F-0001-x.md", ticket_text("F-0001", "feature", "- [ ] first\n- [x] second\n- [ ] third"))

    result = run(SCRIPT, "F-0001")

    assert result.returncode == 0, result.stderr
    assert criteria_of(path) == ["- [ ] F-0001-1: first", "- [x] F-0001-2: second", "- [ ] F-0001-3: third"]
    assert "numbered: F-0001 (3 criteria)" in result.stdout


def test_new_criteria_continue_from_the_highest_id(write_ticket, run):
    path = write_ticket("T-0001-x.md", ticket_text("T-0001", "technical",
                                                   "- [ ] T-0001-4: kept\n- [ ] new\n- [ ] T-0001-2: also kept"))

    assert run(SCRIPT, "T-0001").returncode == 0

    assert criteria_of(path) == ["- [ ] T-0001-4: kept", "- [ ] T-0001-5: new", "- [ ] T-0001-2: also kept"]


def test_deleting_and_reordering_keeps_ids(write_ticket, run):
    path = write_ticket("F-0001-x.md", ticket_text("F-0001", "feature", "- [ ] a\n- [ ] b\n- [ ] c"))
    run(SCRIPT, "F-0001")
    lines = criteria_of(path)
    reordered = "\n".join([lines[2], lines[0]])  # c, a; b deleted
    path.write_text(ticket_text("F-0001", "feature", reordered), encoding="utf-8")

    assert run(SCRIPT, "F-0001").returncode == 0

    assert criteria_of(path) == ["- [ ] F-0001-3: c", "- [ ] F-0001-1: a"]


def test_already_numbered_ticket_is_unchanged(write_ticket, run):
    text = ticket_text("F-0001", "feature", "- [ ] F-0001-1: a\n- [x] F-0001-2: b")
    path = write_ticket("F-0001-x.md", text)

    result = run(SCRIPT, "F-0001")

    assert result.returncode == 0
    assert path.read_text(encoding="utf-8") == text
    assert "numbered:" not in result.stdout


def test_question_tickets_are_left_unnumbered(write_ticket, run):
    text = ticket_text("Q-0001", "question", "- [ ] Decides something")
    path = write_ticket("Q-0001-x.md", text)

    result = run(SCRIPT, "Q-0001")

    assert result.returncode == 0
    assert path.read_text(encoding="utf-8") == text
    assert "skipped: Q-0001 is a question" in result.stdout


def test_without_ids_numbers_every_feature_and_technical_ticket(write_ticket, run):
    f = write_ticket("F-0001-x.md", ticket_text("F-0001", "feature", "- [ ] a"))
    t = write_ticket("T-0001-x.md", ticket_text("T-0001", "technical", "- [ ] b"))
    q_text = ticket_text("Q-0001", "question", "- [ ] c")
    q = write_ticket("Q-0001-x.md", q_text)

    assert run(SCRIPT).returncode == 0

    assert criteria_of(f) == ["- [ ] F-0001-1: a"]
    assert criteria_of(t) == ["- [ ] T-0001-1: b"]
    assert q.read_text(encoding="utf-8") == q_text


def test_only_top_level_checkbox_items_in_acceptance_criteria_are_numbered(write_ticket, run):
    criteria = "<!-- - [ ] commented out -->\n- [ ] a\n  - [ ] nested detail\n- plain bullet\n* [ ] star bullet"
    path = write_ticket("F-0001-x.md", ticket_text("F-0001", "feature", criteria))

    assert run(SCRIPT, "F-0001").returncode == 0

    text = path.read_text(encoding="utf-8")
    assert criteria_of(path) == ["<!-- - [ ] commented out -->", "- [ ] F-0001-1: a", "  - [ ] nested detail",
                                 "- plain bullet", "* [ ] F-0001-2: star bullet"]
    assert "- [ ] not a criterion\n" in text
    assert "- [ ] not a criterion either\n" in text


def test_an_id_with_another_tickets_prefix_is_left_alone(write_ticket, run):
    path = write_ticket("F-0002-x.md", ticket_text("F-0002", "feature", "- [ ] F-0001-7: copied\n- [ ] new"))

    assert run(SCRIPT, "F-0002").returncode == 0

    assert criteria_of(path) == ["- [ ] F-0001-7: copied", "- [ ] F-0002-1: new"]


def test_unknown_ticket_is_an_error(write_ticket, run):
    result = run(SCRIPT, "F-0009")

    assert result.returncode == 1
    assert "F-0009" in result.stderr
