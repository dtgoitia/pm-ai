---
id: F-0009
title: Check product specs for contradictions and duplicates
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: [F-0008]
blocks: []
blocked_by: [Q-0005]
supersedes: []
superseded_by: []
---

## Problem

Structural checks can't see that two tickets contradict each other, duplicate work, or rely on something a decision changed.

## Proposed behaviour

`/pm-semantic-lint` runs the structural checks first, reads the vision, every ticket and every decision, reports contradictions, duplicates, missing relationships and stale references with quoted evidence, then fixes them one by one with the user.

## Acceptance criteria

- [x] F-0009-1: Suggests `/pm-lint` first when structural checks fail
- [x] F-0009-2: Every finding quotes its evidence
- [x] F-0009-3: All findings are reported before anything is fixed
- [x] F-0009-4: Decision outcomes are never edited
- [x] F-0009-5: Slugs and ready statuses are re-synced after fixes
- [x] F-0009-6: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
