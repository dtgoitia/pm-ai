---
id: F-0018
title: Drive the implementation loop from the ticket's status
type: feature
status: idea
created: 2026-11-25T19:45:48+01:00
related_to: []
blocks: [F-0019]
blocked_by: [F-0013, F-0014, F-0015, F-0016, F-0017, Q-0016]
supersedes: []
superseded_by: []
---

## Problem

Each step of the workflow depends on the outcome of the previous one; the next step should follow from the implementation ticket's status and notes.

## Proposed behaviour

The workflow (PDR-0007):

- If `status: implementation_verified`:
  - **Implementation verification notes** say "No errors found" → run "verify product".
  - **Implementation verification notes** list errors → run "task up", then "implement".
- If `status: product_verified`:
  - **Product verification notes** say "No errors found" → delete the implementation ticket, and mark the product ticket as done.
  - **Product verification notes** list errors → run "design implementation" again, and resume the loop.

## Acceptance criteria

- [ ] The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
