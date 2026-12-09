---
id: F-0016
title: Verify the implementation against its proposal
type: feature
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-05T22:52:39+01:00
related_to: []
blocks: [F-0018]
blocked_by: [F-0012, Q-0015]
supersedes: []
superseded_by: []
---

## Problem

After implementing, the code may not match the Proposed implementation.

## Proposed behaviour

`/dev-verify-implementation` is the "verify implementation" step of the implementation loop (PDR-0006). It cross-references the current implementation with the **Proposed implementation**.

- Runs only on an implementation ticket at `verifying_implementation`, which `/dev-code` sets; refuses any other status.
- Compares the changes on the implementation's branch, since it left the main branch, with the Proposed implementation, and reports as misalignments:
  - anything the Proposed implementation calls for that is missing or different
  - a check that is missing or differs from its specification (its command, or the criterion ID it covers) (PDR-0008)
  - a check that fails: it runs every check, and each one must exit 0
  - changes the Proposed implementation doesn't call for (drift)
- Doesn't judge the acceptance criteria: that's verify product.
- Replaces the **Implementation verification notes** on every run (PDR-0009): one list item per misalignment, saying what differs, where, and which part of the Proposed implementation it breaks, so task up can plan fix tasks from it; or "No errors found" when there is none. Never leaves the section empty (PDR-0007).
- Changes nothing else: not the code, the tasks, the Proposed implementation or the Product verification notes. Doesn't ask the user.
- Moves the implementation ticket to `implementation_verified` and stops there; `/dev-implement` reads the notes and picks the next step (PDR-0010). The notes are committed with that status change (PDR-0012).

## Acceptance criteria

- [ ] F-0016-1: `/dev-verify-implementation` is referenced in `README.md`, and the lifecycle diagram labels the step `/dev-verify-implementation`
- [ ] F-0016-2: `/dev-verify-implementation` refuses to run on an implementation ticket whose status isn't `verifying_implementation`
- [ ] F-0016-3: It reports anything the Proposed implementation calls for that is missing or different in the branch's changes
- [ ] F-0016-4: It reports a check that is missing or differs from its specification (command or criterion ID)
- [ ] F-0016-5: It runs every check and reports each one that doesn't exit 0
- [ ] F-0016-6: It reports changes on the branch that the Proposed implementation doesn't call for
- [ ] F-0016-7: It replaces the Implementation verification notes with one list item per misalignment (what, where, and which part of the Proposed implementation), or with "No errors found"; the section is never left empty
- [ ] F-0016-8: It leaves the code, the tasks, the Proposed implementation and the Product verification notes unchanged
- [ ] F-0016-9: It moves the implementation ticket to `implementation_verified` and stops, without starting another step

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-05: refined with the user: named `/pm-verify-implementation`, runs only as a step of the loop; compares the branch's changes with the Proposed implementation, including drift; runs the checks and reports failing ones (amends PDR-0008); notes written so task up can plan fixes from them.
- 2026-12-05: renamed with the user: development skills use the `dev-` prefix; `/pm-next` becomes `/dev-implement`, the implement step becomes `/dev-code` and its statuses `coding` / `coded` (PDR-0011).
