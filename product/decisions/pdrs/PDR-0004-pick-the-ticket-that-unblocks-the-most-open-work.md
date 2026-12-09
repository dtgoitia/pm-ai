---
id: PDR-0004
title: Pick the ticket that unblocks the most open work first
question: Q-0004
created_at: 2026-11-15T19:25:01+01:00
---

## Context

Agents pick work autonomously with `/pm-next`, and `/pm-status` should show the same order the agent will follow.

## Decision

Candidates are `ready` features and technical tickets whose blockers are all `done` or `deprecated`. They are ordered by:

1. the number of open tickets they unblock, directly or transitively (most first);
2. `created_at` (oldest first; tickets without a parsable date go last);
3. ID (lowest first).

## Consequences

- The order lives in one shared module (`scripts/pm_graph.py`), used by both `/pm-next` and `/pm-status`.
- The choice is made by a script, never by the agent.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
