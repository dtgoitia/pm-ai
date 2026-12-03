---
id: F-0013
title: Design an implementation for a product ticket
type: feature
status: idea
created: 2026-11-25T19:45:48+01:00
related_to: []
blocks: [F-0018]
blocked_by: [F-0012, F-0021]
supersedes: []
superseded_by: []
---

## Problem

An agent implementing a product ticket straight away drifts from what the ticket asks and from the existing architecture.

## Proposed behaviour

A "design implementation" skill specifies an implementation that satisfies the product ticket's acceptance criteria with minimal implementation drift.

- Produces an implementation ticket with a **Proposed implementation**, without any tactical specification (tasks) of how to reach it.
- Writes ADRs only for big architectural changes.
- Asks the user for input or clarification when needed.

## Acceptance criteria

- [ ] The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

- Can design implementation capture question tickets when it finds the product spec ambiguous, instead of only asking the user? (moved from Q-0017)

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
