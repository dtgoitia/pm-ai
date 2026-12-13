---
name: pm-deprecate
description: Deprecate a product ticket (retire a shipped feature or drop an unbuilt idea), record why, link the ticket that replaces it, and review the tickets it was blocking. Use when the user runs /pm-deprecate or says a ticket is retired, removed, dropped, obsolete, or replaced by another one.
---

# pm-deprecate

Marks a ticket in `product/tickets/` as `deprecated`, records the rationale, and keeps the relationships around it consistent. Run the bundled script (path relative to this skill's base directory) from the run's worktree (step 2); pass `--product-dir <path>` if the product directory isn't `./product`. Never edit `status`, `deprecated_at`, `supersedes`, `superseded_by`, `blocks` or `blocked_by` by hand: the script writes both sides of every relationship and refuses cycles.

## Steps

1. **Identify the ticket.** If the user didn't give an ID, find the ticket they mean in `product/tickets/` (by title or description) and confirm it with them.

2. **Open a run.** From the project root:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py open deprecate <ID>
   ```

   It prints JSON with the `worktree` this run writes in, on its own branch: `cd` there, and run every later script and edit from it, never in the project root, so the main working tree stays clean (F-0025). `"resumed": true` means an interrupted run on that ticket was reopened, with its changes. `"nested": true` means you're already in an isolated worktree (an implementation worktree, or another skill's run): keep working there, and don't close the run at the end. Deprecating a dependent too, by starting this skill over for it, happens in the same run: its `open` is nested.

3. **Check it.**

   ```bash
   python3 <skill-base-dir>/scripts/deprecate_ticket.py check <ID>
   ```

   It prints the ticket's `status`, the tickets already replacing it (`superseded_by`) and its open `dependents` (tickets it blocks) as JSON. A ticket that is already `deprecated` can't be deprecated again: stop. Any other status is fine: a `done` ticket is being retired, anything else is being dropped before it shipped. Say which one it is. A bug (`B-nnnn`) can be deprecated at any of its statuses (`reported`, `debugging`, `understood`) too, e.g. when it can't be reproduced or turned out not to be a bug.

4. **Capture the rationale.** Ask the user, if it isn't clear from the conversation:
   - **why** it is deprecated (what changed: user needs, cost, a better approach, a decision)
   - **what replaces it**, if anything: an existing ticket, or a new one to capture now
   - for a `done` ticket, **what happens to what shipped** (removed, kept until a date, migrated)

   Don't invent reasons. If the user names a replacement that doesn't exist yet, capture it first, the same way `/pm-capture` does: get its ID and file name with `python3 <skill-base-dir>/../pm-capture/scripts/next_id.py <type> --title "<title>"` and write it from `<skill-base-dir>/../pm-capture/templates/ticket.md` with `status: idea`.

5. **Deprecate it.**

   ```bash
   python3 <skill-base-dir>/scripts/deprecate_ticket.py deprecate <ID> [--superseded-by <REPLACEMENT-ID>]
   ```

   It sets `status: deprecated` and `deprecated_at: <timestamp>`, and with `--superseded-by` writes `superseded_by` on the ticket and `supersedes` on the replacement. It refuses a replacement that is the ticket itself, unknown, already deprecated, or would create a supersession cycle; nothing is changed then.

   Then append a `## Deprecation` section at the end of the ticket's body, written from what the user said:

   ```markdown
   ## Deprecation

   - **Why:** <rationale>
   - **Replaced by:** <REPLACEMENT-ID and title, or "nothing">
   - **What happens to what shipped:** <done tickets only>
   ```

6. **Review the dependents.** The script's output ends with one `dependent:` line per open ticket that the deprecated ticket was blocking. A deprecated blocker counts as closed, so they may have just been unblocked (`ready_but_blocked -> ready`). Go through them one by one with the user:
   - **There is a replacement and the dependent needs it instead:** move the link.

     ```bash
     python3 <skill-base-dir>/scripts/deprecate_ticket.py relink <DEPENDENT-ID> <ID> <REPLACEMENT-ID>
     ```

   - **The dependent no longer needs the deprecated ticket:** drop the link.

     ```bash
     python3 <skill-base-dir>/scripts/deprecate_ticket.py unlink <DEPENDENT-ID> <ID>
     ```

   - **The dependent only made sense with the deprecated ticket:** offer to deprecate it too, starting this skill over for it.
   - **The dependent is still valid as is:** leave it.

   `relink` and `unlink` re-derive the dependent's `ready` / `ready_but_blocked` status and print it when it changes.

7. **Close the run**, whether the skill finished or the user stopped it partway, unless `open` printed `"nested": true`:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py close
   ```

   It commits the run's changes as one commit on the main branch (pass `--message "<text>"` to word it), gives a ticket or decision it created whose ID was taken on the main branch meanwhile the next free one (listed in `renumbered`: use the new ID from then on), and removes the worktree and its branch. Then `cd` back to the project root. If it refuses (a merge conflict, or uncommitted changes in the main working tree), tell the user why: the worktree is kept, and `/pm-status` lists it.

8. **Report** what was deprecated, what replaces it, and what happened to each dependent.
