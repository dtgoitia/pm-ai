---
id: PDR-0002
title: Ticket lifecycle with derived ready statuses
question: Q-0002
created: 2026-11-15T19:25:01+01:00
---

## Context

Tickets start as vague ideas and must be clarified before an agent can build them. Some ready tickets still wait on other work.

## Decision

Statuses: `idea` → `clarifying` → `ready` / `ready-but-blocked` → `in-progress` → `done`, and `deprecated` from any status.

- A ticket is `ready` when its problem and proposed behaviour are written, it has acceptance criteria and no open questions, and the user approved it.
- `ready` and `ready-but-blocked` are derived: a ticket is `ready-but-blocked` while any blocker is neither `done` nor `deprecated`. Skills never choose between them by hand.
- `in-progress` doubles as a claim, so concurrent agents never pick the same ticket.
- `done` and `deprecated` record a timestamp (`completed`, `deprecated`).

## Consequences

- Only `idea` and `clarifying` tickets can be refined.
- Every change to blockers re-derives the ready status deterministically (`scripts/sync_ready_status.py`).
- A deprecated blocker counts as closed, which can unblock dependents.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
