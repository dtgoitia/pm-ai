---
id: PDR-0005
title: Split checks into token-free structural lint and token-heavy semantic lint
question: Q-0005
created_at: 2026-11-15T19:25:01+01:00
---

## Context

Structural checks are deterministic and cheap; content checks require reading the vision, every ticket and every decision.

## Decision

- `/pm-lint` runs local scripts only and costs no tokens: duplicate IDs, file names vs titles, relationships, question/decision links, ready statuses.
- `/pm-semantic-lint` reads the whole corpus and reports contradictions, duplicates, missing relationships and stale references, backed by quotes. It runs the structural checks first.
- Both report before fixing, and fix only what the user confirms (except deterministic fixes: slugs and ready statuses).

## Consequences

- Structural lint can run automatically (see ADR-0005); semantic lint runs on request.
- A decision's outcome is never edited by a fix: a wrong decision needs a new question.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
