---
id: Q-0015
title: What form do the deterministic checks take?
type: question
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-11-29T20:25:32+01:00
decision: PDR-0008
related_to: [F-0021]
blocks: [F-0016, F-0017]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The proposed implementation includes deterministic checks that verify the product ticket's acceptance criteria, and both verification skills rely on them.

## Proposed behaviour

Options include tests in the project, scripts, or commands written in the proposed implementation.

## Acceptance criteria

- [ ] Decides what form a check takes (tests in the project, scripts in the implementation ticket, or commands in the Proposed implementation)
- [ ] Decides how checks map to the product ticket's acceptance criteria
- [ ] Decides what happens to acceptance criteria that can't be checked deterministically
- [ ] Decides which skill specifies, writes, confirms and runs the checks

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
