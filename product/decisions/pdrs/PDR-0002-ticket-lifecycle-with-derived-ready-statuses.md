---
id: PDR-0002
title: Ticket lifecycle with derived ready statuses
question: Q-0002
created_at: 2026-11-15T19:25:01+01:00
---

## Context

Tickets start as vague ideas and must be clarified before an agent can build them. Some ready tickets still wait on other work.

## Decision

Statuses: `idea` → `clarifying` → `ready` / `ready_but_blocked` → `in_progress` → `done`, and `deprecated` from any status.

- A ticket is `ready` when its problem and proposed behaviour are written, it has acceptance criteria and no open questions, and the user approved it.
- `ready` and `ready_but_blocked` are derived: a ticket is `ready_but_blocked` while any blocker is neither `done` nor `deprecated`. Skills never choose between them by hand.
- `in_progress` doubles as a claim, so concurrent agents never pick the same ticket.
- `done` and `deprecated` record a timestamp (`completed_at`, `deprecated_at`).
- An `in_progress` ticket goes back to `clarifying` when designing its implementation finds it unclear: what's unclear is written into its open questions, and its implementation ticket is deleted (F-0013). This is the only backward transition.

## Consequences

- Only `idea` and `clarifying` tickets can be refined.
- Every change to blockers re-derives the ready status deterministically (`scripts/sync_ready_status.py`).
- A deprecated blocker counts as closed, which can unblock dependents.
- A ticket sent back to `clarifying` goes through `/pm-refine` and the user's approval again before `/dev-implement` can pick it, and starts a new implementation loop.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
- 2026-11-29: statuses switched from hyphens to underscores (`ready-but-blocked` → `ready_but_blocked`, `in-progress` → `in_progress`).
- 2026-12-05: amended while refining F-0013: an unclear `in_progress` ticket goes back to `clarifying`.
- 2026-12-05: amended with the user: `/pm-next` renamed to `/dev-implement` (PDR-0011).
