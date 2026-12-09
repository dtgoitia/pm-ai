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


def write_with_status(write_ticket, ticket_id: str, status: str, criteria: str):
    text = (f"---\nid: {ticket_id}\ntitle: x\ntype: feature\nstatus: {status}\n---\n\n"
            f"## Acceptance criteria\n\n{criteria}\n\n## Open questions\n")
    return write_ticket(f"{ticket_id}-x.md", text)


def test_missing_ids_are_not_flagged_while_refining(write_ticket, run):
    write_with_status(write_ticket, "F-0001", "idea", "- [ ] no id")
    write_with_status(write_ticket, "F-0002", "clarifying", "- [ ] no id")

    result = run(SCRIPT)

    assert result.returncode == 0, result.stderr


def test_missing_ids_are_flagged_from_ready_on(write_ticket, run):
    paths = {status: write_with_status(write_ticket, f"F-000{n}", status, "- [ ] no id")
             for n, status in enumerate(("ready", "ready_but_blocked", "in_progress", "done"), start=1)}

    assert problems(run(SCRIPT)) == [
        f"missing ID: F-000{n} has a criterion without an ID: \"no id\" ({paths[status]})"
        for n, status in enumerate(paths, start=1)]


def test_wrong_ids_are_still_flagged_while_refining(write_ticket, run):
    path = write_with_status(write_ticket, "F-0002", "clarifying", "- [ ] F-0001-1: a\n- [ ] F-0002-1: b\n- [ ] F-0002-1: c")

    assert problems(run(SCRIPT)) == [f"wrong prefix: F-0001-1 in F-0002 has another ticket's prefix ({path})",
                                     f"duplicate ID: F-0002-1 is used 2 times in F-0002 ({path})"]
