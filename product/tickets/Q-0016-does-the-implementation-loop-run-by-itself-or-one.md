---
id: Q-0016
title: Does the implementation loop run by itself or one step at a time?
type: question
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-03T19:44:38+01:00
decision: PDR-0010
related_to: []
blocks: [F-0018]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The loop can be driven by the user invoking each skill, or by an orchestrating skill.

## Proposed behaviour

Options:

- an orchestrating skill runs the steps by itself
- the user invokes each step's skill
- both

## Acceptance criteria

- [ ] Decides whether the loop is driven by an orchestrating skill, by the user invoking each step's skill, or both
- [ ] Decides who moves the implementation ticket through the in-between statuses (e.g. `implemented` → `verifying_implementation`)
- [ ] Decides whether there is a limit on loop-backs before asking the user, and if so, what it is

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
