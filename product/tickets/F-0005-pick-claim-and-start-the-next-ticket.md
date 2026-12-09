---
id: F-0005
title: Pick, claim and start the next ticket
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: [F-0004, F-0018, F-0019]
blocks: []
blocked_by: [Q-0004, Q-0007]
supersedes: []
superseded_by: []
---

## Problem

An agent looking for work must choose deterministically and avoid colliding with other agents.

## Proposed behaviour

`/pm-next` runs a script that picks the next unblocked `ready` feature or technical ticket and claims it (`in_progress`), then briefs the task from the ticket and its related tickets and decisions, and implements it against its acceptance criteria.

## Acceptance criteria

- [x] F-0005-1: Questions are never picked
- [x] F-0005-2: The picked ticket is set to `in_progress` by the script
- [x] F-0005-3: `--dry-run` shows the pick without claiming
- [x] F-0005-4: When nothing is picked, explains which blockers or questions hold work up
- [x] F-0005-5: Stops if the ticket has no acceptance criteria or open questions
- [x] F-0005-6: Suggests `/pm-complete` instead of marking the ticket done itself
- [x] F-0005-7: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
