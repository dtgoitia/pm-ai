---
name: dev-task-up
description: Break an implementation ticket's Proposed implementation into a numbered checklist of small tasks, each carrying its own tests, then hand over to /dev-code. A step of the implementation loop driven by /dev-implement; runs only on an implementation ticket at `tasking_up`. Use when the loop reaches task up, or the user runs /dev-task-up <product ticket ID>.
---

# dev-task-up

The "task up" step of the implementation loop (PDR-0006). It plans the transition from the current code to the implementation ticket's **Proposed implementation** as a sequence of small tasks in its **Tasks** section, at `product/implementations/<product ticket ID>.md`. Run the bundled script (path relative to this skill's base directory) from the project root, or from the implementation's worktree; pass `--product-dir <path>` if the product directory isn't `./product`.

The argument is the product ticket's ID (e.g. `F-0013`).

## Steps

1. **Check.**

   ```bash
   python3 <skill-base-dir>/scripts/task_up.py check <ID>
   ```

   It prints JSON: the implementation ticket and product ticket paths, the existing `tasks`, the `next_task_number`, whether this is a `loop_back` (tasks already exist), and the `implementation_verification_notes`. If it refuses (the ticket isn't at `tasking_up`, or there's no implementation ticket), say so and stop: this skill only runs as that step of the loop.

2. **Read.** The implementation ticket's **Proposed implementation** (the target state and its checks), the product ticket and its acceptance criteria, and the parts of the code the Proposed implementation touches. On a loop-back, also read the **Implementation verification notes**: each error there needs a task that fixes it.

3. **Plan the tasks.** Make the tactical choices yourself, without asking the user.
   - **Start from the current code**, not from scratch: on a loop-back, plan only the fix tasks for the errors in the notes, and never redo checked tasks.
   - **Small:** each task can be finished in one go and leaves the project working (it builds, and existing tests pass).
   - **Each task carries its own tests:** assign each check of the Proposed implementation to the task whose implementation it verifies, and name it in that task (the command, or the acceptance criterion ID it covers); `/dev-code` writes and commits those tests before the code that makes them pass. Say so in the task when it can't be tested.
   - **Follow the design:** never change the Proposed implementation. If it looks wrong or unclear, still task what it says; verify implementation catches the mismatch, and redesign is `/dev-design`'s job.
   - One line per task, starting with a verb, saying what changes and where.

4. **Write them.** Pass the tasks on stdin, one per line, in order:

   ```bash
   python3 <skill-base-dir>/scripts/task_up.py append <ID> <<'TASKS'
   <first task>
   <second task>
   TASKS
   ```

   It appends them to **Tasks** as `- [ ] <n>. <task>`, numbered from the highest existing number + 1, and leaves existing tasks and every other section unchanged. Never edit the implementation ticket by hand.

5. **Hand over.**

   ```bash
   python3 <skill-base-dir>/scripts/task_up.py finish <ID>
   ```

   It moves the implementation ticket `tasking_up` → `tasked_up` → `coding` (it refuses if there's no unchecked task). Then start `/dev-code <ID>`. If `/dev-code` isn't installed yet, stop and tell the user the ticket is ready to code.

6. **Report** the tasks added (numbers and text) and the new status.
