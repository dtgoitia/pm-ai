---
id: Q-0008
title: What may the bundled scripts depend on?
type: question
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
decision: ADR-0003
related_to: []
blocks: [T-0001]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

Skills are installed at user level and run inside arbitrary projects, which may have no virtual environment or a different toolchain.

## Proposed behaviour

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- Answered by ADR-0003: Bundled scripts use only the Python standard library.
- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
