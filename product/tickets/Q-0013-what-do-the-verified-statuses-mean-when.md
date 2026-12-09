---
id: Q-0013
title: What do the verified statuses mean when misalignments were found?
type: question
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-11-29T17:41:53+01:00
decision: PDR-0007
related_to: []
blocks: [F-0012]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

In the workflow, `status: implementation_verified` can come with non-empty verification notes, so the name reads as "passed" while it only means "checked". The same goes for `product_verified`.

## Proposed behaviour

Options: keep the names; rename them (e.g. `implementation_checked`); or split each into a passed and a failed status.

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
