---
id: F-0004
title: Show what is ready, in progress and blocked
type: feature
status: done
created: 2026-11-15T19:25:01+01:00
completed: 2026-11-15T19:25:01+01:00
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

- [x] Never changes any file
- [x] Ready tickets appear in the order `/pm-next` picks them
- [x] Blocked tickets list their open blockers
- [x] Questions are marked as answered by people
- [x] Stale statuses are pointed to `/pm-lint`
- [x] The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
