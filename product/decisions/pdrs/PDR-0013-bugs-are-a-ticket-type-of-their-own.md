---
id: PDR-0013
title: Bugs are a ticket type of their own
question: Q-0019
created_at: 2026-12-13T20:51:07+01:00
---

## Context

Users want to register bugs as tickets (F-0023), but PDR-0001 only allows three ticket types: feature, technical and question. A bug could either be a ticket type of its own, or a feature or technical ticket marked as a bug.

## Decision

- A bug is a ticket type of its own: `bug` (`B-nnnn`), a fourth type alongside `feature`, `technical` and `question`.
- This revisits PDR-0001, which allowed only those three types.

## Consequences

- F-0023 defines how bugs are captured and handled, starting from this type.

## Notes / history
