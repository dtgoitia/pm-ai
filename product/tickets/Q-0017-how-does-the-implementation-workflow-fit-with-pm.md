---
id: Q-0017
title: How does the implementation workflow fit with pm-next and pm-complete?
type: question
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-03T21:19:22+01:00
decision: PDR-0011
related_to: []
blocks: [F-0019]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

`/pm-next` claims a ticket and implements it directly, overlapping with the implement skill; the workflow ends by marking the product ticket done, overlapping with `/pm-complete`.

## Proposed behaviour

PDR-0010 leaves two hand-over points to this question: starting the loop on a ready product ticket, and completing the product ticket once the loop ends.

## Acceptance criteria

- [ ] Decides who starts the implementation loop on a ready product ticket (`/pm-next`, the orchestrating skill, or `/pm-next` handing over to it), and so who sets `ready → designing_implementation`
- [ ] Decides who marks the product ticket done once both verifications pass (`/pm-complete` or the orchestrating skill), and who deletes the implementation ticket
- [ ] Decides what status the product ticket has while its implementation ticket goes through the loop (e.g. it stays `in_progress`)
- [ ] Decides whether `technical` tickets go through the implementation workflow, as well as features

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-03: moved "can design implementation capture question tickets?" to F-0013.
