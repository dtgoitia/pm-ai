---
name: pm-complete
description: Mark a product ticket as done and unblock the tickets that depend on it; for a question, record its outcome as a decision (PDR or ADR). Use when the user runs /pm-complete or says a ticket is finished, shipped, deployed, or a question has been answered.
---

# pm-complete

Marks a ticket in `product/tickets/` as `done`, and moves the tickets it was blocking from `ready_but_blocked` to `ready` once nothing else blocks them. Run the bundled scripts (paths relative to this skill's base directory) from the run's worktree (step 2); pass `--product-dir <path>` if the product directory isn't `./product`.

## Steps

1. **Identify the ticket.** If the user didn't give an ID, find the ticket they mean in `product/tickets/` (by title or description) and confirm it with them.

2. **Open a run.** From the project root:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py open complete <ID>
   ```

   It prints JSON with the `worktree` this run writes in, on its own branch: `cd` there, and run every later script and edit from it, never in the project root, so the main working tree stays clean (F-0025). `"resumed": true` means an interrupted run on that ticket was reopened, with its changes. `"nested": true` means you're already in an isolated worktree (an implementation worktree, or another skill's run): keep working there, and don't close the run at the end. Called by `/dev-implement`, you're in its implementation worktree, so `open` prints `"nested": true`: `/dev-implement` commits the work there.

3. **Check it.**

   ```bash
   python3 <skill-base-dir>/scripts/complete_ticket.py check <ID>
   ```

   It prints the ticket's `type`, `status` and `open_blockers` as JSON. Then, with the user:
   - **Status:** `done` or `deprecated` can't be completed, so stop. Any status other than `in_progress` is unusual: say so and ask the user to confirm before going on.
   - **Blockers:** if `open_blockers` isn't empty, list them (ID, title, status) and ask the user to confirm completing the ticket anyway.
   - **Acceptance criteria:** read the ticket's `## Acceptance criteria` section and go through each criterion with the user, who confirms it is met. If any isn't, stop: the ticket isn't done. If the section is empty, ask the user to confirm the ticket is done as intended.

   **Called by `/dev-implement`** at the end of the implementation loop, in the implementation's worktree: product verification already found "No errors found", which confirms the acceptance criteria (PDR-0011). Don't ask the user about the criteria, the status or the blockers; go straight to step 5. Run by hand, always ask.

4. **Questions only: record the decision.** A `question` is answered by a decision record, written before the question is completed.
   - Ask the user what was decided and why, if it isn't clear from the conversation.
   - Propose its kind and let the user confirm: **PDR** (product decision) if it changes what users see or can do, **ADR** (architecture decision) if it changes how the system is built.
   - Agree on a short title, then get the ID and file path:

     ```bash
     python3 <skill-base-dir>/scripts/next_decision_id.py <pdr|adr> --title "<title>"
     ```

   - Read `<skill-base-dir>/templates/decision.md` and write it to the path printed by the script, exactly as printed: PDRs live in `product/decisions/pdrs/` and ADRs in `product/decisions/adrs/` (create the directory if missing). Fill in `id`, `title`, `question` (the question's ID), `created_at` (`date -Iseconds`) and the body from what the user said. Don't invent rationale.

5. **Complete it.**

   ```bash
   python3 <skill-base-dir>/scripts/complete_ticket.py complete <ID> [--decision <PDR-nnnn|ADR-nnnn>]
   ```

   `--decision` is required for questions, and only allowed for them. The script sets `status: done` and `completed_at: <timestamp>` (plus `decision:` for questions), then updates the ticket's direct dependents. Don't edit these fields by hand.

6. **Close the run**, whether the skill finished or the user stopped it partway, unless `open` printed `"nested": true`:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py close
   ```

   It commits the run's changes as one commit on the main branch (pass `--message "<text>"` to word it), gives a ticket or decision it created whose ID was taken on the main branch meanwhile the next free one (listed in `renumbered`: use the new ID from then on), and removes the worktree and its branch. Then `cd` back to the project root. If it refuses (a merge conflict, or uncommitted changes in the main working tree), tell the user why: the worktree is kept, and `/pm-status` lists it.

7. **Report** what happened, from the script's output:
   - `now ready:` dependents moved to `ready`
   - `still blocked:` dependents waiting on other tickets, and which ones
   - `no longer blocked:` dependents with no open blockers whose status isn't `ready` yet (e.g. `clarifying`); suggest `/pm-refine` for them
