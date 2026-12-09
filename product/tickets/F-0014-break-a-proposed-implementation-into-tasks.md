---
id: F-0014
title: Break a proposed implementation into tasks
type: feature
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-05T21:14:06+01:00
related_to: []
blocks: [F-0015, F-0018]
blocked_by: [F-0012, Q-0014]
supersedes: []
superseded_by: []
---

## Problem

A proposed implementation is too large to implement in one go, and an agent needs to be able to stop and resume.

## Proposed behaviour

`/dev-task-up` is the "task up" step of the implementation loop (PDR-0006). It breaks the transition from the current implementation to the **Proposed implementation** into a sequence of small tasks.

- Runs only on an implementation ticket at `tasking_up`; refuses any other status.
- Fills in the implementation ticket's **Tasks** section as a numbered checklist (`- [ ] 1. …`). Numbers are never reused (PDR-0009), so a task can be referred to, and the checkboxes let an agent stop and resume at any time.
- Plans the tasks from the current implementation, so earlier work isn't redone.
- Each task is small enough to finish in one go and leaves the project working.
- Each task carries its own tests: each check in the Proposed implementation is assigned to the task whose implementation it verifies, and `/dev-code` writes it first (PDR-0008, PDR-0012).
- Never changes the Proposed implementation. Makes tactical choices itself, without asking the user; a mismatch with the design is caught by verify implementation.
- On a loop-back from implementation verification, reads the **Implementation verification notes** and appends fix tasks, continuing the numbering; completed tasks stay checked (PDR-0009). Never changes either verification notes section.
- Then moves the implementation ticket `tasking_up` → `tasked_up` → `coding`, and starts `/dev-code` (PDR-0010).

## Acceptance criteria

- [ ] F-0014-1: `/dev-task-up` is referenced in `README.md`, and the lifecycle diagram labels the task-up step `/dev-task-up`
- [ ] F-0014-2: `/dev-task-up` refuses to run on an implementation ticket whose status isn't `tasking_up`
- [ ] F-0014-3: It writes the Tasks section as a numbered checklist (`- [ ] <n>. <task>`)
- [ ] F-0014-4: Each check in the Proposed implementation is assigned to the task whose implementation it verifies
- [ ] F-0014-5: It leaves the Proposed implementation and both verification notes sections unchanged
- [ ] F-0014-6: On a loop-back, it appends tasks that fix the errors in the Implementation verification notes, numbered from the highest existing task + 1, and leaves existing tasks and their checkboxes unchanged
- [ ] F-0014-7: It moves the implementation ticket from `tasking_up` through `tasked_up` to `coding`, and starts `/dev-code`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-05: refined with the user: named `/pm-task-up`, runs only as a step of the loop; aligned with PDR-0008 to PDR-0010; tasks are small, leave the project working and write checks first; tactical choices are made without asking the user, and the product ticket is never sent back to `clarifying` from this step.
- 2026-12-05: amended with the user while refining F-0015: each task carries its own tests, instead of checks being written by earlier tasks (PDR-0012).
- 2026-12-05: renamed with the user: development skills use the `dev-` prefix; `/pm-next` becomes `/dev-implement`, the implement step becomes `/dev-code` and its statuses `coding` / `coded` (PDR-0011).
