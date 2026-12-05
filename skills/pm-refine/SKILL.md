---
name: pm-refine
description: Clarify and refine a product ticket's requirements with the user (problem, proposed behaviour, acceptance criteria, open questions, relationships to other tickets) until it is ready to implement. Use when the user runs /pm-refine or wants to clarify, flesh out, refine or get an idea/ticket ready.
---

# pm-refine

Guides the user through refining an `idea` or `clarifying` ticket in `product/tickets/` until it is ready to implement. Run the bundled scripts from the project root (paths relative to this skill's base directory); pass `--product-dir <path>` if the product directory isn't `./product`. Only `idea` and `clarifying` tickets can be refined.

## Steps

1. **Pick the ticket.** If the user didn't name one, list the tickets that need refinement:

   ```bash
   python3 <skill-base-dir>/scripts/refine_ticket.py list
   ```

   It prints the `idea` and `clarifying` tickets as JSON, in the order ready tickets are picked for development (the same list as `/pm-status`'s **Needs refinement**). Show them (ID, title, status, and how many tickets each one unblocks) in that order, suggest the first one, and ask which one to refine. If the list is empty, say so and suggest `/pm-capture`.

2. **Start.**

   ```bash
   python3 <skill-base-dir>/scripts/refine_ticket.py start <ID>
   ```

   This moves an `idea` to `clarifying`; a ticket already `clarifying` is left as is. Any other status is refused: say so and stop.

3. **Check where it stands.**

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

4. **Relationships.** When the conversation reveals that this ticket depends on, unblocks, replaces or relates to another ticket, edit the relationship with the shared script, which writes both tickets at once and refuses cycles:

   ```bash
   python3 <skill-base-dir>/scripts/relate.py add|remove <A> <relation> <B>
   ```

   `<relation>` is one of `blocks`, `blocked_by`, `supersedes`, `superseded_by` or `related_to`. Never edit these fields by hand. If the other ticket doesn't exist yet, offer `/pm-capture` first.

5. **Ready.** When `check` reports nothing `missing`, show the user the refined ticket (problem, behaviour, acceptance criteria) and ask them to approve it as ready. Only with their explicit approval run:

   ```bash
   python3 <skill-base-dir>/scripts/refine_ticket.py ready <ID>
   ```

   It sets `ready`, or `ready_but_blocked` if one of its blockers is still open (it names them). Never set either status by hand. If the user doesn't approve, leave the ticket `clarifying` and note what's left in `## Open questions`.

6. **Summarize** the ticket's status and what changed, and what's still open if it isn't ready.
