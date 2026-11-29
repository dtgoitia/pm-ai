---
id: Q-0017
title: How does the implementation workflow fit with pm-next and pm-complete?
type: question
status: idea
created: 2026-11-25T19:45:48+01:00
related_to: []
blocks: [F-0019]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

`/pm-next` claims a ticket and implements it directly, overlapping with the implement skill; the workflow ends by marking the product ticket done, overlapping with `/pm-complete`.

## Proposed behaviour

To decide:

- Does the product ticket stay `in_progress` for the whole loop?
- Are `technical` tickets in scope, as well as features?
- Can design implementation capture question tickets when it finds the product spec ambiguous, instead of only asking the user?

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
