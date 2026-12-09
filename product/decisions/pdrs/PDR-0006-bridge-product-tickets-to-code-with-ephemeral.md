---
id: PDR-0006
title: Bridge product tickets to code with ephemeral implementation tickets
question: Q-0011
created_at: 2026-11-25T19:45:48+01:00
---

## Context

Today `/pm-next` claims a ticket and implements it in one go. There is no record of the intended implementation, no resumable plan, and nothing checks the result against the acceptance criteria before `/pm-complete`.

## Decision

- Each product ticket being implemented gets one **implementation ticket**, which bridges the transition from the current implementation to one where the product ticket is satisfied.
- This implementation ticket is **ephemeral**: deleted once the product ticket is implemented. What must outlive it is recorded as ADRs (for big architectural changes) and in the code.
- An implementation ticket has four sections:
  - Proposed implementation: including deterministic checks that verify the product ticket's acceptance criteria
  - Tasks
  - Implementation verification notes
  - Product verification notes
- The work goes through five steps, each a skill: design implementation → task up → code → verify implementation → verify product.
- Two loops: misalignments found by verifying the implementation send the work back to task up (then implement); misalignments found by verifying the product send it back to design implementation. When both verifications pass, the implementation ticket is deleted and the product ticket is marked done.

## Consequences

- The workflow is delivered by F-0012 to F-0019.
- Details are left open in Q-0012 to Q-0017: storage, status semantics, loop-backs, the form of the checks, automation, and the fit with `/pm-next` and `/pm-complete`.

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-05: amended with the user: the implement step became the code step (PDR-0011).
