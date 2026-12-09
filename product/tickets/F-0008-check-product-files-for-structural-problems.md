---
id: F-0008
title: Check product files for structural problems
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: [F-0009]
blocks: [F-0011]
blocked_by: [Q-0003, Q-0005]
supersedes: []
superseded_by: []
---

## Problem

Hand edits and agent mistakes corrupt the product files: duplicate IDs, stale file names, broken links, stale statuses.

## Proposed behaviour

`/pm-lint` runs token-free scripts that report duplicate IDs, file names out of sync with titles, relationship problems (self links, unknown IDs, one-sided pairs, cycles), question/decision link problems, and stale ready statuses, and helps fix them.

## Acceptance criteria

- [x] F-0008-1: Duplicate IDs are re-assigned only with the user's confirmation
- [x] F-0008-2: Slug renames and ready statuses are fixed deterministically after a dry run
- [x] F-0008-3: Relationship and decision problems are fixed only after the user confirms
- [x] F-0008-4: Ready statuses are synced only once relationships are clean
- [x] F-0008-5: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
