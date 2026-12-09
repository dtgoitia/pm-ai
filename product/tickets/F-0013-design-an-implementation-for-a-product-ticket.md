---
id: F-0013
title: Design an implementation for a product ticket
type: feature
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-05T21:21:40+01:00
related_to: []
blocks: [F-0018]
blocked_by: [F-0012, F-0021]
supersedes: []
superseded_by: []
---

## Problem

An agent that implements a product ticket straight away drifts from what the ticket asks and from the existing architecture.

## Proposed behaviour

`/dev-design` is the "design implementation" step of the implementation loop (PDR-0006). It specifies an implementation that satisfies the product ticket's acceptance criteria with minimal drift from the existing implementation and architecture.

- Runs only on an implementation ticket at `designing_implementation`, which `/dev-implement` sets (PDR-0011); refuses any other status.
- Reads the product ticket, its related tickets and decisions (PDRs and ADRs), and the existing code.
- Writes the implementation ticket's **Proposed implementation**: the target state, without any tactical specification (tasks) of how to reach it.
- Specifies the deterministic checks (PDR-0008):
  - each check is a command that passes when it exits 0 and names the acceptance criterion ID it covers
  - every criterion is covered by at least one check, or is marked as not deterministically checkable
  - when the project has a test suite, the checks run tests added to it, and the design says how a test refers to a criterion's ID
- Makes design choices itself, without asking the user. To steer the design, the user writes ADRs, and opens a technical ticket to realign the existing design with them.
- Writes ADRs only for big architectural changes.
- On a loop-back from product verification, reads the **Product verification notes** and revises the Proposed implementation in place (PDR-0009). Never changes either verification notes section.
- When the product ticket is unclear, writes what's unclear into the product ticket's **Open questions**, moves the product ticket from `in_progress` back to `clarifying`, deletes the implementation ticket, and stops the loop. The ticket then goes back through `/pm-refine` and `ready`, and `/dev-implement` starts a new loop.
- Otherwise moves the implementation ticket `designing_implementation` → `implementation_designed` → `tasking_up`, and starts task up (PDR-0010).

## Acceptance criteria

- [ ] F-0013-1: `/dev-design` is referenced in `README.md`, and the lifecycle diagram labels the design step `/dev-design` and shows `in_progress → clarifying` for an unclear product ticket
- [ ] F-0013-2: `/dev-design` refuses to run on an implementation ticket whose status isn't `designing_implementation`
- [ ] F-0013-3: It writes a _Proposed implementation_ that describes the target state and contains no tasks
- [ ] F-0013-4: Every acceptance criterion of the product ticket is covered by at least one check naming its ID, or is marked as not deterministically checkable
- [ ] F-0013-5: It makes design choices without asking the user
- [ ] F-0013-6: On a loop-back, it revises the _Proposed implementation_ in place based on the product verification notes, and leaves both verification notes sections unchanged
- [ ] F-0013-7: When the product ticket is unclear, it adds what's unclear to the product ticket's _Open questions_, moves the product ticket from `in_progress` to `clarifying`, deletes the implementation ticket, and stops the loop
- [ ] F-0013-8: Otherwise it moves the implementation ticket from `designing_implementation` through `implementation_designed` to `tasking_up`, and starts task up

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-05: refined with the user: named `/pm-design`, runs only as a step of the loop; aligned with PDR-0008 to PDR-0011; an unclear product ticket goes back to `clarifying` (instead of capturing a question ticket) and its implementation ticket is deleted; design choices are made without asking the user.
- 2026-12-05: renamed with the user: development skills use the `dev-` prefix; `/pm-next` becomes `/dev-implement`, the implement step becomes `/dev-code` and its statuses `coding` / `coded` (PDR-0011).
