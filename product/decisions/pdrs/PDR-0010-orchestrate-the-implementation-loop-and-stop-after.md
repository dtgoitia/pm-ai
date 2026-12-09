---
id: PDR-0010
title: Orchestrate the implementation loop and stop after three failures in a row
question: Q-0016
created_at: 2026-12-03T19:44:16+01:00
---

## Context

PDR-0006 splits the work into five step skills and two loops, but leaves open whether the loop runs by itself, who moves the implementation ticket from one step to the next, and when the loop stops. The README lifecycle diagram gave most transitions to the step skills, but drew the loop-backs from `verifying_*`, while PDR-0007 decides the next step at `*_verified` from the notes.

## Decision

- **An orchestrating skill drives the implementation loop by itself.** The user doesn't invoke each step's skill.
- **Each step skill moves the ticket through its own statuses, then starts the next step**, as in the README diagram:
  - "design implementation": `designing_implementation` → `implementation_designed` → `tasking_up`
  - "task up": `tasking_up` → `tasked_up` → `coding`
  - "code": `coding` → `coded` → `verifying_implementation`
- **The verification skills stop at their `*_verified` status.** The orchestrating skill reads the notes and sets the next status:
  - at `implementation_verified`: "No errors found" → `verifying_product`; otherwise → `tasking_up`
  - at `product_verified`: "No errors found" → the loop ends; otherwise → `designing_implementation`
- **The orchestrating skill starts the loop** by setting `designing_implementation` when it picks up a ready product ticket.
- **The loop ends once both verifications pass.**
- **If the same verification fails 3 times in a row, the orchestrating skill stops and asks the user to intervene.** The implementation-verification count resets whenever it hands over to product verification.

## Consequences

- The orchestrating skill (F-0018) owns the transitions after each verification and the failure counts.
- "Verify implementation" (F-0016) and "verify product" (F-0017) stop at their `*_verified` status. They don't move the ticket further.
- The README lifecycle diagram shows the verification skills ending at `*_verified`, and the loop-backs leaving from `*_verified` as the orchestrating skill's transitions.
- How picking up and completing fit with `/pm-next` and `/pm-complete` (`ready → designing_implementation`, and marking the product ticket done) stays with Q-0017.
- Where the failure counts are stored is left to F-0018 and F-0012.

## Notes / history

- 2026-12-03: decided with the user while refining Q-0016.
- 2026-12-05: amended with the user: the implement step became the code step, with statuses `coding` and `coded` (PDR-0011).
