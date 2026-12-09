---
id: F-0004
title: Show what is ready, in progress and blocked
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: [F-0005]
blocks: []
blocked_by: [Q-0004]
supersedes: []
superseded_by: []
---

## Problem

The user needs an overview of the work without changing anything.

## Proposed behaviour

`/pm-status` prints ready tickets in `/pm-next`'s order (with how many tickets each unblocks), in-progress tickets, and blocked tickets with their open blockers, then suggests a next step.

## Acceptance criteria

- [x] F-0004-1: Never changes any file
- [x] F-0004-2: Ready tickets appear in the order `/pm-next` picks them
- [x] F-0004-3: Blocked tickets list their open blockers
- [x] F-0004-4: Questions are marked as answered by people
- [x] F-0004-5: Stale statuses are pointed to `/pm-lint`
- [x] F-0004-6: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
