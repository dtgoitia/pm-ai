---
id: F-0006
title: Complete a ticket and record decisions
type: feature
status: done
created: 2026-11-15T19:25:01+01:00
completed: 2026-11-15T19:25:01+01:00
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

- [x] `done` and `deprecated` tickets are refused
- [x] Every acceptance criterion is confirmed by the user
- [x] Questions require a decision whose `question` field names them
- [x] Sets `completed` (and `decision` for questions) by script
- [x] Reports dependents now ready, still blocked, or unblocked but not yet ready
- [x] The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
