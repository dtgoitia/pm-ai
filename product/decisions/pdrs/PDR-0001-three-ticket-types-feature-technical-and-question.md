---
id: PDR-0001
title: Three ticket types: feature, technical and question
question: Q-0001
created_at: 2026-11-15T19:25:01+01:00
---

## Context

A solo developer captures every product idea as a ticket. Some describe what users get, some describe how the system must work, and some are open choices that hold up other work.

## Decision

- `feature` (`F-nnnn`): a capability a user sees.
- `technical` (`T-nnnn`): a non-functional requirement (performance, security, infrastructure, maintainability).
- `question` (`Q-nnnn`): an open issue that blocks work; its outcome is a decision record instead of code: a **PDR** (product decision, `product/decisions/pdrs/`) when it changes what users see or can do, an **ADR** (architecture decision, `product/decisions/adrs/`) when it changes how the system is built.
- A decision answers exactly one question: the decision's `question` field and the question's `decision` field point at each other.

## Consequences

- `/pm-capture` classifies every idea into one of the three types with the user before creating it.
- `/pm-next` never picks questions; `/pm-complete` requires a decision record to close one.
- Decisions can only be created by answering a question, so a decision taken outside a question needs a question ticket to be recorded.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
- 2026-12-13: PDR-0013 adds a fourth ticket type, `bug` (`B-nnnn`), answering Q-0019.
