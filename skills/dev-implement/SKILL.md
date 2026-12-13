---
name: dev-implement
description: Implement the next ready product ticket (feature or technical) — or resume one with its ID — by driving the implementation loop in its own git worktree: design, task up, code, verify the implementation, verify the product, looping back on errors, then complete the ticket and merge the work. Use when the user runs /dev-implement, or asks to implement, build or work on the next ticket.
---

# dev-implement

The orchestrating skill of the implementation loop (PDR-0010, PDR-0011, PDR-0012). It doesn't implement anything itself: it claims a ready product ticket, gives it a worktree and an implementation ticket, and runs the step skills one after another until both verifications pass, then completes the ticket and merges the work into the main branch. Run the bundled scripts (paths relative to this skill's base directory) from the project's main working tree, which must have the main branch checked out; pass `--product-dir <path>` if the product directory isn't `./product`.

- `/dev-implement` picks and starts the next ready ticket. It never resumes a loop: it can't tell an abandoned one from another agent's running one.
- `/dev-implement <ID>` resumes the loop of an `in_progress` ticket from where it stopped, resetting the failure counts (the user has stepped in).

## Steps

1. **Start or resume.**
   - **Without an ID:** pick and claim the next ticket:

     ```bash
     python3 <skill-base-dir>/scripts/next_ticket.py
     ```

     It prints JSON and, if it picked a ticket, has already set its `status: in_progress`. Never choose or claim a ticket by hand: the script picks the ready feature or technical ticket that unblocks the most open work (then the oldest, then the lowest ID), and never a question or a bug (bugs are investigated with `/dev-debug`, and their fix tickets are picked instead). If `picked` is `null`, say why from `waiting` (tickets held up by open blockers; name them, especially questions) and `ready_questions` (questions waiting for an answer, recorded with `/pm-complete`), or suggest `/pm-refine` or `/pm-capture` if both are empty, and stop. Add `--dry-run` to only see what would be picked.

     Then create its worktree and implementation ticket:

     ```bash
     python3 <skill-base-dir>/scripts/worktree.py start <ID>
     ```

     It commits the claim on the main branch, creates `.worktrees/<ID>-<n>/` on the branch `dev/<ID>-<n>`, and the implementation ticket there at `designing_implementation`. Brief the user: the ticket's ID, title, problem and acceptance criteria, and the worktree.
   - **With an ID:**

     ```bash
     python3 <skill-base-dir>/scripts/loop.py resume <ID>
     ```

     It resets the failure counts and prints the next step, as in step 2.

2. **Next step.**

   ```bash
   python3 <skill-base-dir>/scripts/loop.py next <ID>
   ```

   It reads the implementation ticket in the worktree, applies the transitions this skill owns, and prints JSON with the `action`:
   - `run`: run `skill` (`/dev-design`, `/dev-task-up`, `/dev-code`, `/dev-verify-implementation` or `/dev-verify-product`) with the product ticket's ID, **from the `worktree`** (`cd` there first: its `product/` is the one to change, and each status change is committed on its branch). After a verification, it has decided the next step from the notes: "No errors found" moves on, errors loop back to `/dev-task-up` (implementation) or `/dev-design` (product). Then run step 2 again.
   - `complete`: both verifications passed; go to step 3.
   - `stop`: tell the user the `reason` (a verification failed 3 times in a row, or a step stopped without an outcome) and the worktree to inspect, and stop. They resume with `/dev-implement <ID>`.

   A step skill can also stop the loop by itself; then stop too, and tell the user why:
   - `/dev-design` found the product ticket unclear: it moved it back to `clarifying` in the worktree. Commit that on the main branch, keeping the worktree and branch:

     ```bash
     python3 <skill-base-dir>/scripts/worktree.py send-back <ID>
     ```

     The ticket goes back through `/pm-refine`; once it's ready again, `/dev-implement` starts a new attempt.
   - `/dev-code` couldn't do a task: the user decides how to go on, then resumes with `/dev-implement <ID>`.

3. **Complete and merge.**
   1. Merge the main branch into the development branch and run every check again:

      ```bash
      python3 <skill-base-dir>/scripts/worktree.py integrate <ID>
      ```

      If it refuses (a merge conflict, or a check failing against the current main branch), stop and tell the user: the worktree and branch are kept.
   2. Run `/pm-complete <ID>` **from the worktree**. Product verification's "No errors found" confirms the acceptance criteria, so it doesn't ask the user (PDR-0011).
   3. Squash the work into one commit on the main branch, and remove the worktree and branch:

      ```bash
      python3 <skill-base-dir>/scripts/worktree.py merge <ID>
      ```

4. **Report** the outcome: the commit on the main branch and the tickets it unblocked; or why the loop stopped, the worktree and branch kept for inspection, and how to resume.
