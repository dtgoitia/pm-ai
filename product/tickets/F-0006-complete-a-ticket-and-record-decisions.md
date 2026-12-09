---
id: F-0006
title: Complete a ticket and record decisions
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: [F-0018, F-0019]
blocks: []
blocked_by: [Q-0001, Q-0002]
supersedes: []
superseded_by: []
---

## Problem

Finished work must be closed and the tickets waiting on it unblocked; answered questions must leave a decision record.

## Proposed behaviour

`/pm-complete` checks the ticket's status and blockers, walks through its acceptance criteria with the user, writes a PDR or ADR for questions, sets `done` with a timestamp, and updates its dependents.

## Acceptance criteria

- [x] F-0006-1: `done` and `deprecated` tickets are refused
- [x] F-0006-2: Every acceptance criterion is confirmed by the user
- [x] F-0006-3: Questions require a decision whose `question` field names them
- [x] F-0006-4: Sets `completed_at` (and `decision` for questions) by script
- [x] F-0006-5: Reports dependents now ready, still blocked, or unblocked but not yet ready
- [x] F-0006-6: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
