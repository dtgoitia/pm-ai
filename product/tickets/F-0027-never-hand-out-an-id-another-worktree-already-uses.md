---
id: F-0027
title: Never hand out an ID another worktree already uses
type: feature
status: idea
created_at: 2026-12-13T22:53:01+01:00
related_to: []
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

Since F-0025, each PM skill run works in its own worktree. `next_id.py` and `next_decision_id.py` only read the product directory of the worktree they run in, so two runs going at the same time (two `/pm-capture`s, or a `/pm-capture` and a `/dev-debug` creating its fix ticket) can hand out the same ID. `pm_run.py close` repairs this afterwards: the second run to merge gets its ticket renumbered. But until then, the user and the agent have been using the old ID, and anything written outside that run (the conversation, other runs' tickets, notes) still points at it.

## Proposed behaviour

- `next_id.py` and `next_decision_id.py` also scan every other worktree of the repository (`git worktree list`), including files not yet committed, so concurrent runs never hand out the same ID.
- The renumbering when a run closes stays, as a fallback for a run that started before another one took the number.

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-12-13: captured after F-0025 shipped, as the cheapest of three options to stop concurrent runs from clashing (the other two, refusing to resume a possibly live run and recording every ticket a run touches, need a product decision on locking). Related to F-0025.
