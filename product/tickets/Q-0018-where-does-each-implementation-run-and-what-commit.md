---
id: Q-0018
title: Where does each implementation run, and what commit trail does it leave?
type: question
status: done
created_at: 2026-12-05T19:12:02+01:00
completed_at: 2026-12-05T19:12:17+01:00
decision: PDR-0012
related_to: [F-0022]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The implementation loop (PDR-0010) changes code and the implementation ticket over many steps, possibly across sessions, without the user. When a verification fails and the loop needs human inspection, the user has no trail to debug what the agent did.

## Proposed behaviour

To decide: where each implementation runs, which points of the loop are committed, and how the result reaches the main branch.

## Acceptance criteria

- [ ] Decides where each implementation runs
- [ ] Decides which points of the implementation loop are committed
- [ ] Decides how the finished implementation reaches the main branch

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-12-05: captured and answered with the user while refining F-0015.
