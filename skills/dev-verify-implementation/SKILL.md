---
name: dev-verify-implementation
description: Verify that the code matches an implementation ticket's Proposed implementation — what it calls for, its checks (present and passing), and no drift — and record the outcome in the Implementation verification notes. A step of the implementation loop driven by /dev-implement; runs only on an implementation ticket at `verifying_implementation` and stops at `implementation_verified`. Use when the loop reaches implementation verification, or the user runs /dev-verify-implementation <product ticket ID>.
---

# dev-verify-implementation

The "verify implementation" step of the implementation loop (PDR-0006). It cross-references the current implementation with the **Proposed implementation** of `product/implementations/<product ticket ID>.md`, and records the outcome in its **Implementation verification notes** (PDR-0007). It doesn't judge the acceptance criteria: that's verify product. Run the bundled script (path relative to this skill's base directory) from the project root, or from the implementation's worktree; pass `--product-dir <path>` if the product directory isn't `./product`.

The argument is the product ticket's ID (e.g. `F-0016`).

## Steps

1. **Start.**

   ```bash
   python3 <skill-base-dir>/scripts/verify_implementation.py start <ID>
   ```

   It clears the Implementation verification notes (only this run's outcome counts) and prints JSON: the `proposed_implementation`, its `checks`, the `tasks`, and the `changed_files` since the branch left the main branch (the one checked out in the main working tree, where `/dev-implement` claims and merges; pass `--base <branch>` to compare with another), uncommitted changes included. If it refuses (the ticket isn't at `verifying_implementation`, or there's no implementation ticket), say so and stop: this skill only runs as that step of the loop.

2. **Run the checks.**

   ```bash
   python3 <skill-base-dir>/scripts/verify_implementation.py run-checks <ID>
   ```

   It runs every check command of the Proposed implementation and reports each one's exit code; each `failed` criterion is a misalignment.

3. **Compare.** Read the changed files (`git diff` against the base) next to the Proposed implementation. Each of these is a misalignment:
   - anything the Proposed implementation calls for that is missing or different in the changes
   - a check that is missing or differs from its specification: its command, the tests it runs, or the criterion ID it covers
   - a check that fails (step 2)
   - a change the Proposed implementation doesn't call for (drift), other than the implementation ticket itself

   Change nothing: not the code, the tasks, the Proposed implementation or the Product verification notes. Don't ask the user.

4. **Record the outcome.** One list item per misalignment, saying what differs, where (file, function), and which part of the Proposed implementation it breaks, so `/dev-task-up` can plan the fix tasks from it:

   ```bash
   python3 <skill-base-dir>/scripts/verify_implementation.py write-notes <ID> <<'NOTES'
   - `<file>`: <what differs> (Proposed implementation: <which part>)
   NOTES
   ```

   When there is none, write exactly `No errors found`. It replaces the notes and refuses anything else (empty notes, prose outside list items).

5. **Finish.**

   ```bash
   python3 <skill-base-dir>/scripts/verify_implementation.py finish <ID>
   ```

   It moves the implementation ticket to `implementation_verified` and stops there: don't start another step. `/dev-implement` reads the notes and picks the next one (PDR-0010).

6. **Report** the outcome: "No errors found", or the misalignments.
