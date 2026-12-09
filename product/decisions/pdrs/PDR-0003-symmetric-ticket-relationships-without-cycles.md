---
id: PDR-0003
title: Symmetric ticket relationships without cycles
question: Q-0003
created_at: 2026-11-15T19:25:01+01:00
---

## Context

Relationships are stored in each ticket's frontmatter, edited by agents and by hand.

## Decision

- Relationships: `blocks` / `blocked_by`, `supersedes` / `superseded_by`, and the undirected `related_to`.
- Every relationship is written on both tickets at once.
- Self links, unknown IDs and cycles (in the blocking graph and in the supersession graph) are refused when adding, and reported by `/pm-lint`.
- A blocker counts whether it is declared on the blocked ticket or on the blocker.

## Consequences

- `scripts/relate.py` is the one way skills add or remove links.
- Deprecating a ticket reviews each ticket it was blocking: relink to the replacement, drop the link, deprecate it too, or keep it.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
