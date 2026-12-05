---
name: dev-code
description: Carry out an implementation ticket's tasks in order, tests first, with one commit for each task's failing tests and one for the code that makes them pass, both tagged with the task ID; then hand over to verify implementation. A step of the implementation loop driven by /dev-implement; runs only on an implementation ticket at `coding`. Use when the loop reaches coding, or the user runs /dev-code <product ticket ID>.
---

# dev-code

The "code" step of the implementation loop (PDR-0006). It carries out the **Tasks** of `product/implementations/<product ticket ID>.md`, tests first, leaving a commit trail tagged with each task's ID (`<product ticket ID>-T<n>`, e.g. `F-0015-T3`) (PDR-0012). Run the bundled script (path relative to this skill's base directory) from the project root, or from the implementation's worktree; pass `--product-dir <path>` if the product directory isn't `./product`. The script runs checks and makes commits in the root of the git repository holding the product directory.

The argument is the product ticket's ID (e.g. `F-0015`).

## Steps

1. **Check.**

   ```bash
   python3 <skill-base-dir>/scripts/code.py check <ID>
   ```

   It prints JSON: the `next_task` to code (the first unchecked one, with its task ID), every task, and the `checks` of the Proposed implementation. If it refuses (the ticket isn't at `coding`, or there's no implementation ticket), say so and stop: this skill only runs as that step of the loop. If `next_task` is `null`, go to step 4.

2. **Code the next task**, then repeat from step 1 until no task is left. Read the task, the Proposed implementation and the code it touches; do only what the task says.
   1. **Tests first.** Write the task's tests: the checks of the Proposed implementation assigned to it, as tests in the project's test suite when it has one. Then commit them; the script runs them and refuses if they already pass, or if they didn't run at all (any exit code but 1, e.g. an import or collection error): they must fail for the right reason, so fix the test setup first:

      ```bash
      python3 <skill-base-dir>/scripts/code.py commit-tests <ID> <n> --check "<command running the task's tests>"
      ```

      Skip this when the task can't be tested (e.g. documentation).
   2. **Implement** until the task's tests pass, then check the task off and commit; the script runs the tests again and refuses if they fail:

      ```bash
      python3 <skill-base-dir>/scripts/code.py commit-code <ID> <n> --check "<command running the task's tests>"
      ```

      Leave out `--check` only for a task that can't be tested.

   Never add, reword or reorder tasks, and never edit the Proposed implementation or either verification notes section: only the script changes the implementation ticket, by checking tasks off. Work the task's description doesn't cover is missing work: leave it for verify implementation to report, and task up to add.

3. **A task that can't be done** (it contradicts the code or the design, or needs something only the user can provide): stop the loop and ask the user, saying which task and why. Leave the task unchecked and the ticket at `coding`; nothing else changes.

4. **Hand over.** Once every task is checked:

   ```bash
   python3 <skill-base-dir>/scripts/code.py finish <ID>
   ```

   It moves the implementation ticket `coding` → `coded` → `verifying_implementation`. Then start `/dev-verify-implementation <ID>`. If it isn't installed yet, stop and tell the user the ticket is ready to verify.

5. **Report** the tasks coded with their commits, and the new status (or the task that stopped the loop, and why).
