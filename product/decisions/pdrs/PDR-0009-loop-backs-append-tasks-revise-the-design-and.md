---
id: PDR-0009
title: Loop-backs append tasks, revise the design and rewrite notes
question: Q-0014
created_at: 2026-11-29T20:28:50+01:00
---

## Context

When verification sends the implementation loop back (PDR-0006), the implementation ticket already holds a Proposed implementation, tasks and verification notes from the earlier pass. The next step follows from the `*_verified` status and its notes (PDR-0007), so notes left over from an earlier pass must never be read as the outcome of the current one.

## Decision

- **Tasks:** "task up" appends new tasks, continuing the numbering. Completed tasks stay checked, as a record of what was already done, and task numbers keep their meaning. The new tasks take the transition from the current implementation, without redoing earlier tasks.
- **Proposed implementation:** "design implementation" revises it in place. It describes the target state, not a history; earlier versions are in git.
- **Verification notes:** each verification skill replaces its own notes section whenever it runs, and no other skill changes them.
  - The workflow reads a notes section only at its `*_verified` status, which is reached only after that verification has just rewritten the section, so it never reads notes from an earlier pass.
  - Until then, the earlier notes stay readable: "task up" reads **Implementation verification notes** to plan the fix tasks, and "design implementation" reads **Product verification notes** to revise the design.

## Consequences

- "Task up" (F-0014) appends rather than replaces, and reads the implementation verification notes on a loop-back.
- "Design implementation" (F-0013) reads the product verification notes on a loop-back.
- "Verify implementation" (F-0016) and "verify product" (F-0017) overwrite their notes section on every run.
- The implementation ticket format (F-0012) needs no extra field to track stale notes.

## Notes / history

- 2026-11-29: decided with the user while refining Q-0014.
