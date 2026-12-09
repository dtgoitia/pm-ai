---
id: F-0011
title: Lint product files automatically after each agent turn
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: []
blocks: []
blocked_by: [F-0008, Q-0010]
supersedes: []
superseded_by: []
---

## Problem

Users and agents forget to run `/pm-lint` after editing tickets.

## Proposed behaviour

A hook snapshots the product frontmatter when a prompt is submitted and, when the agent stops, runs the `/pm-lint` checks if anything changed, making the agent fix problems.

## Acceptance criteria

- [x] F-0011-1: Runs only when the frontmatter of a ticket or decision changed during the turn
- [x] F-0011-2: On problems, exits 2 with the report so the agent keeps working
- [x] F-0011-3: Only warns when the agent is already continuing because of a stop hook
- [x] F-0011-4: Never changes product files
- [x] F-0011-5: Ignores projects without `product/tickets/` up to the git root

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
