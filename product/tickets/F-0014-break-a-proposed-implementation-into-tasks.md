---
id: F-0014
title: Break a proposed implementation into tasks
type: feature
status: idea
created: 2026-11-25T19:45:48+01:00
related_to: []
blocks: [F-0015, F-0018]
blocked_by: [F-0012, Q-0014]
supersedes: []
superseded_by: []
---

## Problem

A proposed implementation is too large to implement in one go, and an agent needs to be able to stop and resume.

## Proposed behaviour

A "task-up" skill creates a sequence of small units of work that an agent is expected to implement to transition from the current implementation to the **Proposed implementation**.

- Fills in the **Tasks** section of the implementation ticket.
- Each task is numbered, so it can be referred to.
- Each task has a checkbox, to track how far the implementation has progressed and let an agent stop and resume at any time.

## Acceptance criteria

- [ ] The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
