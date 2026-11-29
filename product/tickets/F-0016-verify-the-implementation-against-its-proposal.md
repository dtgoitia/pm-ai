---
id: F-0016
title: Verify the implementation against its proposal
type: feature
status: idea
created: 2026-11-25T19:45:48+01:00
related_to: []
blocks: [F-0018]
blocked_by: [F-0012, Q-0015]
supersedes: []
superseded_by: []
---

## Problem

After implementing, the code may not match the proposed implementation.

## Proposed behaviour

A "verify implementation" skill cross-references the current implementation with the **Proposed implementation**.

- Records any misalignment between the current implementation and the proposed one in **Implementation verification notes**, or an explicit "No errors found" when there is none (PDR-0007).

## Acceptance criteria

- [ ] The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
