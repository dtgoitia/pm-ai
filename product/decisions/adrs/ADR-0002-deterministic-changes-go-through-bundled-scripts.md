---
id: ADR-0002
title: Deterministic changes go through bundled scripts
question: Q-0007
created_at: 2026-11-15T19:25:01+01:00
---

## Context

Each skill is a `SKILL.md` that an agent follows; some steps need judgement, others are mechanical.

## Decision

- Every mechanical step (IDs, claiming, status transitions, relationships, ready statuses, slugs, picking) is done by a Python script bundled with the skill, run from the project root with an optional `--product-dir`.
- Skills tell the agent never to edit `status`, relationship or timestamp fields by hand.
- Scripts print their results (often JSON) for the agent to report, and refuse invalid operations without changing anything.
- The agent keeps the judgement: classifying, wording, deciding with the user.

## Consequences

- Scripts are covered by tests, so the deterministic part of the workflow is reliable.
- Logic shared by several skills lives in the repository's top-level `scripts/`.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
