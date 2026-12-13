---
name: pm-refine
description: Clarify and refine a product ticket's requirements with the user (problem, proposed behaviour, acceptance criteria, open questions, relationships to other tickets) until it is ready to implement. Use when the user runs /pm-refine or wants to clarify, flesh out, refine or get an idea/ticket ready.
---

# pm-refine

Guides the user through refining an `idea` or `clarifying` ticket in `product/tickets/` until it is ready to implement. Run the bundled scripts (paths relative to this skill's base directory) from the run's worktree once it's open (step 2), and from the project root before; pass `--product-dir <path>` if the product directory isn't `./product`. Only `idea` and `clarifying` tickets can be refined.

## Steps

1. **Pick the ticket.** If the user didn't name one, list the tickets that need refinement:

   ```bash
   python3 <skill-base-dir>/scripts/refine_ticket.py list
   ```

   It prints the `idea` and `clarifying` tickets as JSON, in the order ready tickets are picked for development (the same list as `/pm-status`'s **Needs refinement**). Show them (ID, title, status, and how many tickets each one unblocks) in that order, suggest the first one, and ask which one to refine. If the list is empty, say so and suggest `/pm-capture`.

2. **Open a run.** From the project root:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py open refine <ID>
   ```

   It prints JSON with the `worktree` this run writes in, on its own branch: `cd` there, and run every later script and edit from it, never in the project root, so the main working tree stays clean (F-0025). `"resumed": true` means an interrupted run on that ticket was reopened, with its changes. `"nested": true` means you're already in an isolated worktree (an implementation worktree, or another skill's run): keep working there, and don't close the run at the end.

3. **Start.**

   ```bash
   python3 <skill-base-dir>/scripts/refine_ticket.py start <ID>
   ```

   This moves an `idea` to `clarifying`; a ticket already `clarifying` is left as is. Any other status is refused: say so and stop.

4. **Check where it stands.**

   ```bash
   python3 <skill-base-dir>/scripts/refine_ticket.py check <ID>
   ```

   `missing` lists what keeps the ticket from being ready. Read the ticket, then work through the gaps with the user, one section at a time:
   - **Problem:** who has the problem, and why it matters.
   - **Proposed behaviour:** what the user will see or what the system will do. Keep it about behaviour, not implementation.
   - **Acceptance criteria:** a list of concrete, checkable statements (`- [ ] …`), one per ticket. They define when the ticket is done.
   - **Open questions:** the decisions still missing. Each question the user answers is removed from the list and its answer written into the right section. Unanswered ones stay listed, and the ticket stays `clarifying`.

   Ask questions and propose wording, but write only what the user agrees to; don't invent requirements. Edit the ticket's body directly. Whenever you've written acceptance criteria, number them:

   ```bash
   python3 <skill-base-dir>/scripts/number_criteria.py <ID>
   ```

   It gives every criterion without an ID the next one (`- [ ] <ID>-<n>: …`, the highest number in the ticket + 1) and leaves existing IDs and question tickets alone. Write new criteria without an ID and never renumber existing ones: implementation tickets point at them. Then re-run `check`.

5. **Relationships.** When the conversation reveals that this ticket depends on, unblocks, replaces or relates to another ticket, edit the relationship with the shared script, which writes both tickets at once and refuses cycles:

   ```bash
   python3 <skill-base-dir>/scripts/relate.py add|remove <A> <relation> <B>
   ```

   `<relation>` is one of `blocks`, `blocked_by`, `supersedes`, `superseded_by` or `related_to`. Never edit these fields by hand. If the other ticket doesn't exist yet, offer `/pm-capture` first.

6. **Ready.** When `check` reports nothing `missing`, show the user the refined ticket (problem, behaviour, acceptance criteria) and ask them to approve it as ready. Only with their explicit approval run:

   ```bash
   python3 <skill-base-dir>/scripts/refine_ticket.py ready <ID>
   ```

   It sets `ready`, or `ready_but_blocked` if one of its blockers is still open (it names them). Never set either status by hand. If the user doesn't approve, leave the ticket `clarifying` and note what's left in `## Open questions`.

7. **Close the run**, whether the skill finished or the user stopped it partway, unless `open` printed `"nested": true`:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py close
   ```

   It commits the run's changes as one commit on the main branch (pass `--message "<text>"` to word it), gives a ticket or decision it created whose ID was taken on the main branch meanwhile the next free one (listed in `renumbered`: use the new ID from then on), and removes the worktree and its branch. Then `cd` back to the project root. If it refuses (a merge conflict, or uncommitted changes in the main working tree), tell the user why: the worktree is kept, and `/pm-status` lists it. If the user stops before the ticket is ready, leave it `clarifying` with what's still open under `## Open questions` before closing: `/pm-refine <ID>` resumes it from the main branch.

8. **Summarize** the ticket's status and what changed, and what's still open if it isn't ready.
