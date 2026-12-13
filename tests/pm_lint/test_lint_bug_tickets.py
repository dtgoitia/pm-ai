"""Every pm-lint check accepts bug tickets (`B-nnnn`), their statuses, and their lack of Problem or criteria.

Criterion F-0023-10.
"""

import pytest

BUG = """---
id: B-0001
title: Crash on save
type: bug
status: {status}
created_at: 2026-12-13T10:00:00+01:00
related_to: [F-0001]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Steps to reproduce

1. Save.

## Expected vs. actual behaviour

Expected a file, got a crash.

## Findings

The writer closes the file twice.

## Open questions

## Notes / history
"""

FIX = """---
id: F-0001
title: Save without crashing
type: feature
status: idea
created_at: 2026-12-13T11:00:00+01:00
related_to: [B-0001]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

Saving crashes (B-0001).
"""

CHECKS = ["check_duplicates.py", "check_relations.py", "check_decisions.py", "check_criteria.py",
          "check_implementations.py"]


@pytest.mark.parametrize("status", ["reported", "debugging", "understood"])
@pytest.mark.parametrize("script", CHECKS)
def test_F_0023_10_bug_passes_every_check(run, write_ticket, status, script):
    write_ticket("B-0001-crash-on-save.md", BUG.format(status=status))
    write_ticket("F-0001-save-without-crashing.md", FIX)

    result = run(script)

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""


def test_F_0023_10_bug_file_name_matches_title(run, write_ticket, ticket_names):
    write_ticket("B-0001-old-title.md", BUG.format(status="reported"))
    write_ticket("F-0001-save-without-crashing.md", FIX)

    result = run("sync_slugs.py")

    assert result.returncode == 0, result.stderr
    assert "B-0001-crash-on-save.md" in ticket_names()


def test_F_0023_10_duplicate_bug_ids_are_found(run, write_ticket):
    write_ticket("B-0001-crash-on-save.md", BUG.format(status="reported"))
    write_ticket("B-0001-other.md", BUG.format(status="reported").replace("Crash on save", "Other"))

    result = run("check_duplicates.py")

    assert result.returncode == 1
    assert "duplicate ID B-0001" in result.stderr
