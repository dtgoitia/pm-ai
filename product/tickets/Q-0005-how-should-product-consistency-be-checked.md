---
id: Q-0005
title: How should product consistency be checked?
type: question
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
decision: PDR-0005
related_to: []
blocks: [F-0008, F-0009]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

Product files can be corrupted structurally (broken links, duplicate IDs, stale statuses) and semantically (contradictions, duplicates). The first is cheap to check often; the second needs an LLM to read everything.

## Proposed behaviour

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- Answered by PDR-0005: Split checks into token-free structural lint and token-heavy semantic lint.
- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
