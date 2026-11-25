---
id: Q-0016
title: Does the implementation loop run by itself or one step at a time?
type: question
status: idea
created: 2026-11-25T19:45:48+01:00
related_to: []
blocks: [F-0018]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The loop can be driven by the user invoking each skill, or by an orchestrating skill.

## Proposed behaviour

To decide:

- Who moves the ticket through the in-between statuses (e.g. `implemented` → `verifying_implementation`)?
- Is there a limit on iterations before asking the user?

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
