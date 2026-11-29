---
name: pm-next
description: Pick the next unblocked, ready product ticket (feature or technical), claim it by moving it to in_progress, brief the task from the ticket and its related tickets and decisions, and start implementing it. Use when the user runs /pm-next or asks what to work on next, or for the next ticket/task to pick up.
---

# pm-next

Picks the next ticket to implement from `product/tickets/` and starts working on it. Run the bundled script (path relative to this skill's base directory) from the project root; pass `--product-dir <path>` if the product directory isn't `./product`.

## Steps

1. **Pick and claim.**

   ```bash
   python3 <skill-base-dir>/scripts/next_ticket.py
   ```

   It prints JSON and, if it picked a ticket, has already set its `status: in_progress`, so other agents won't pick it too. Never choose or claim a ticket by hand; the script decides deterministically:
   - **candidates:** features and technical tickets that are `ready` and whose blockers are all `done` or `deprecated`. Questions are never picked, since people answer them.
   - **order:** the candidate that unblocks the most open tickets (directly or transitively) comes first, then the oldest `created`, then the lowest ID.

   To see what would be picked without claiming it (e.g. when the user only asks what's next), add `--dry-run`.

2. **Nothing picked** (`picked` is `null`): tell the user, then use the rest of the output to say why:
   - `waiting`: ready tickets held up by `open_blockers`. Name the blockers, especially questions (they need an answer, recorded with `/pm-complete`).
   - `ready_questions`: unblocked questions waiting for an answer.
   - If both are empty, suggest `/pm-refine` to get more tickets `ready`, or `/pm-capture` for new ones.

   Stop here.

3. **Brief.** Read the picked ticket (`path`) and every file in `context`: its related, blocking, blocked and superseded tickets, and the decisions (PDRs/ADRs) that answered related questions. Summarise for the user:
   - the ID, title and type, and why this ticket was picked (`unblocks` lists the open tickets it unblocks)
   - the problem and the proposed behaviour
   - the acceptance criteria, which define when the ticket is done
   - constraints from the decisions and related tickets

   If the ticket turns out not to be implementable (its open questions aren't answered, or the acceptance criteria are missing), say so and stop: the user can move it back with `/pm-refine`.

4. **Start working.** Implement the ticket in the project, guided by its acceptance criteria. When every criterion is met, tell the user and suggest `/pm-complete <ID>`. Don't mark the ticket as done yourself.
