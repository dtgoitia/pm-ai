"""check_criteria.py: acceptance criterion IDs of feature and technical tickets."""

SCRIPT = "check_criteria.py"


def write(write_ticket, ticket_id: str, ticket_type: str, criteria: str):
    text = (f"---\nid: {ticket_id}\ntitle: x\ntype: {ticket_type}\nstatus: ready\n---\n\n"
            f"## Acceptance criteria\n\n{criteria}\n\n## Open questions\n")
    return write_ticket(f"{ticket_id}-x.md", text)


def problems(result) -> list[str]:
    return result.stderr.splitlines()


def test_numbered_criteria_have_no_problems(write_ticket, run):
    write(write_ticket, "F-0001", "feature", "- [ ] F-0001-1: a\n- [x] F-0001-3: b")
    write(write_ticket, "Q-0001", "question", "- [ ] Decides something")

    result = run(SCRIPT)

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["no acceptance criterion problems found"]


def test_criterion_without_id(write_ticket, run):
    path = write(write_ticket, "T-0001", "technical", "- [ ] T-0001-1: a\n- [ ] no id here")

    result = run(SCRIPT)

    assert result.returncode == 1
    assert problems(result) == [f"missing ID: T-0001 has a criterion without an ID: \"no id here\" ({path})"]


def test_duplicate_id(write_ticket, run):
    path = write(write_ticket, "F-0001", "feature", "- [ ] F-0001-1: a\n- [ ] F-0001-1: b")

    assert problems(run(SCRIPT)) == [f"duplicate ID: F-0001-1 is used 2 times in F-0001 ({path})"]


def test_id_with_another_tickets_prefix(write_ticket, run):
    path = write(write_ticket, "F-0002", "feature", "- [ ] F-0001-1: copied")

    assert problems(run(SCRIPT)) == [f"wrong prefix: F-0001-1 in F-0002 has another ticket's prefix ({path})"]


def test_question_criteria_are_not_checked(write_ticket, run):
    write(write_ticket, "Q-0001", "question", "- [ ] no id\n- [ ] Q-0001-1: with id")

    assert run(SCRIPT).returncode == 0
