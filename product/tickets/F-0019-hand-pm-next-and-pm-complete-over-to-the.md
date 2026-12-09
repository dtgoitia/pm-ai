---
id: F-0019
title: Hand pm-next and pm-complete over to the implementation workflow
type: feature
status: deprecated
created_at: 2026-11-25T19:45:48+01:00
deprecated_at: 2026-12-05T20:11:21+01:00
related_to: [F-0005, F-0006, F-0022]
blocks: []
blocked_by: [Q-0017]
supersedes: []
superseded_by: [F-0018]
---

## Problem

Today `/pm-next` claims a ticket and implements it directly, and `/pm-complete` closes it; both overlap with the implementation workflow.

## Proposed behaviour

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.

## Deprecation

- **Why:** PDR-0011 made `/pm-next` the orchestrating skill, so handing `/pm-next` and `/pm-complete` over to the implementation workflow is the same work as driving the loop; merged into F-0018 while refining it on 2026-12-05.
- **Replaced by:** F-0018 (Drive the implementation loop from the ticket's status)
