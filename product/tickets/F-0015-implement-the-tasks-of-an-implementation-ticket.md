---
id: F-0015
title: Implement the tasks of an implementation ticket
type: feature
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-05T22:43:33+01:00
related_to: [F-0022]
blocks: [F-0018]
blocked_by: [F-0014]
supersedes: []
superseded_by: []
---

## Problem

The tasks of an implementation ticket need to be carried out, possibly across several sessions.

## Proposed behaviour

`/dev-code` is the "code" step of the implementation loop (PDR-0006). It carries out the implementation ticket's **Tasks**.

- Runs only on an implementation ticket at `coding`; refuses any other status.
- Carries out the tasks in number order, starting from the first unchecked one, and checks each task off as soon as it is done, so a later session resumes from the first unchecked task.
- For each task, tests first (PDR-0008):
  - writes the task's tests, runs them and confirms they fail, then commits them; skipped when the task can't be tested
  - writes the implementation until the tests pass, then commits it with the task's checkbox checked
  - both commits carry the task's ID (`<product ticket ID>-T<n>`, e.g. `F-0015-T3`) (PDR-0012)
- Does only what the tasks say: doesn't add, reword or reorder tasks, and doesn't change the Proposed implementation or either verification notes section. Missing work is caught by verify implementation, and task up then adds tasks for it.
- If a task can't be done, stops the loop and asks the user, leaving the task unchecked and the ticket at `coding`.
- When every task is checked, moves the implementation ticket `coding` → `coded` → `verifying_implementation`, and starts verify implementation (PDR-0010).

## Acceptance criteria

- [ ] F-0015-1: `/dev-code` is referenced in `README.md`, and the lifecycle diagram labels the code step `/dev-code`
- [ ] F-0015-2: `/dev-code` refuses to run on an implementation ticket whose status isn't `coding`
- [ ] F-0015-3: It carries out the tasks in number order, starting from the first unchecked one, and checks each one off as soon as it is done
- [ ] F-0015-4: For each testable task, its tests are run and fail before its implementation is written
- [ ] F-0015-5: For each testable task, it makes one commit with the task's tests and another with the implementation that makes them pass; for a task that can't be tested, only the implementation commit
- [ ] F-0015-6: Every task commit carries the task's ID (`<product ticket ID>-T<n>`)
- [ ] F-0015-7: It leaves the task list (apart from checkboxes), the Proposed implementation and both verification notes sections unchanged
- [ ] F-0015-8: When a task can't be done, it stops the loop and asks the user, leaving the task unchecked and the ticket at `coding`
- [ ] F-0015-9: When every task is checked, it moves the implementation ticket from `coding` through `coded` to `verifying_implementation`, and starts verify implementation

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-05: refined with the user: named `/pm-implement`, runs only as a step of the loop; resumes from the first unchecked task; tests first within each task, with a commit for the tests and one for the implementation, both carrying the task ID (PDR-0012); stops and asks the user when a task can't be done.
- 2026-12-05: renamed with the user: development skills use the `dev-` prefix; `/pm-next` becomes `/dev-implement`, the implement step becomes `/dev-code` and its statuses `coding` / `coded` (PDR-0011).
