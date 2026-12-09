---
id: Q-0010
title: How is structural lint enforced while agents edit tickets?
type: question
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
decision: ADR-0005
related_to: []
blocks: [F-0011]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

Agents and people may edit product files directly; relying on someone remembering to run `/pm-lint` lets corruption slip in.

## Proposed behaviour

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- Answered by ADR-0005: Run pm-lint checks from an agent Stop hook.
- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
