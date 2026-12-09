---
id: F-0003
title: Refine a ticket until it is ready
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: []
blocks: []
blocked_by: [Q-0002, Q-0003, Q-0007]
supersedes: []
superseded_by: []
---

## Problem

Ideas are too vague for an agent to implement; they need a problem, behaviour, acceptance criteria and no open questions.

## Proposed behaviour

`/pm-refine` moves an `idea` to `clarifying`, reports what is missing, works through each gap with the user, edits relationships through `relate.py`, and with the user's explicit approval sets `ready` (or `ready_but_blocked`).

## Acceptance criteria

- [x] F-0003-1: Only `idea` and `clarifying` tickets can be refined
- [x] F-0003-2: `check` lists what keeps the ticket from being ready
- [x] F-0003-3: Relationships are written on both tickets and cycles are refused
- [x] F-0003-4: The ready status is set by the script, only after the user approves
- [x] F-0003-5: Unanswered questions stay in `## Open questions` and keep the ticket `clarifying`
- [x] F-0003-6: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
