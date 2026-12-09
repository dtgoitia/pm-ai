---
id: ADR-0006
title: Store implementation tickets under product/implementations keyed by product ticket ID
question: Q-0012
created_at: 2026-11-25T20:29:57+01:00
---

## Context

Implementation tickets are ephemeral and belong to exactly one product ticket (PDR-0006). Their location and naming decide whether `/pm-lint`, `/pm-next`, `/pm-status` and ID generation see them.

## Decision

- Implementation tickets live under `product/implementations/<product-ticket-id>.md`.
- There is one implementation ticket per product ticket.
- An implementation ticket has no ID of its own: it is identified by the ID of the product ticket it implements.

## Consequences

- Implementation tickets live outside `product/tickets/`.
- F-0012 defines the implementation ticket format at this location.

## Notes / history

- 2026-11-25: answers Q-0012, moved from its proposed behaviour.
