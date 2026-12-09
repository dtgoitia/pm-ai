---
id: Q-0014
title: What happens to tasks and notes when the loop goes back?
type: question
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-11-29T20:32:02+01:00
decision: PDR-0009
related_to: []
blocks: [F-0014]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

When verification sends the loop back, the implementation ticket already holds a proposed implementation, tasks and verification notes from the earlier pass. The next step follows from the verification notes (PDR-0007), so notes left over from an earlier pass could be read as the outcome of the current one.

## Proposed behaviour

To decide:

- Does task-up append tasks (continuing the numbering) or replace them?
- Does design implementation overwrite the proposed implementation?
- Who clears the verification notes, and when?

## Acceptance criteria

- [ ] Decides whether task-up appends tasks or replaces them on a loop-back
- [ ] Decides whether design implementation overwrites the proposed implementation on a loop-back
- [ ] Decides which skill clears the verification notes, and when

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
