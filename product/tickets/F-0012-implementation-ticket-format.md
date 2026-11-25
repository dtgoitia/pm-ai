---
id: F-0012
title: Implementation ticket format
type: feature
status: idea
created: 2026-11-25T19:45:48+01:00
related_to: [Q-0011]
blocks: [F-0013, F-0014, F-0016, F-0017]
blocked_by: [Q-0012, Q-0013]
supersedes: []
superseded_by: []
---

## Problem

Turning a product ticket into code needs a working document that bridges the transition from the current implementation to one where the product ticket is satisfied (PDR-0006).

## Proposed behaviour

An implementation ticket, one per product ticket being implemented. It is ephemeral: deleted once the product ticket is implemented.

- **Metadata:**
  - `product_ticket`: the ID of the product ticket it implements
  - `status`: can take any of the following values:
    - `designing_implementation`
    - `implementation_designed`
    - `tasking_up`
    - `tasked_up`
    - `implementing`
    - `implemented`
    - `verifying_implementation`
    - `implementation_verified`
    - `verifying_product`
    - `product_verified`
- **Sections:**
  - **Proposed implementation:** includes deterministic checks that verify the product ticket's acceptance criteria
  - **Tasks**
  - **Implementation verification notes**
  - **Product verification notes**

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
