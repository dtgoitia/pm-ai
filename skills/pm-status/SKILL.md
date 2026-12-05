---
name: pm-status
description: Show which product tickets are ready to be picked up, in progress and blocked (and by what). Read-only. Use when the user runs /pm-status or asks for the status of the product tickets, what's ready, what's being worked on, or what's blocked.
---

# pm-status

Reports the tickets in `product/tickets/` that are ready, in progress and blocked. It never changes any file. Run the bundled script (path relative to this skill's base directory) from the project root; pass `--product-dir <path>` if the product directory isn't `./product`.

## Steps

1. **Get the report.**

   ```bash
   python3 <skill-base-dir>/scripts/status.py
   ```

   It prints JSON with three groups, built from each ticket's `status` field as written:
   - `ready`: `ready` tickets, already in the order `/dev-implement` picks them (most open work unblocked first, then oldest, then lowest ID). `unblocks` lists the open tickets each one unblocks.
   - `in_progress`: `in_progress` tickets.
   - `blocked`: `ready_but_blocked` tickets, with their `open_blockers` (ID, title, type, status).

   Keep the order and grouping the script gives; don't re-sort or regroup tickets by hand.

2. **Show it** as three short sections, **Ready**, **In progress** and **Blocked**, one line per ticket: ID, title and type. Say "none" for an empty section. Add:
   - **Ready:** the number of tickets it unblocks, when there are any. Mark questions: people answer them (recorded with `/pm-complete`), so `/dev-implement` never picks them, even when they're first.
   - **Blocked:** its open blockers (ID, title, status).

3. **Suggest a next step**, briefly, from what the report shows:
   - a ready feature or technical ticket: `/dev-implement` picks the first one
   - a ready question, especially one blocking other tickets: answer it and record the decision with `/pm-complete <ID>`
   - nothing ready or in progress: `/pm-refine` to get tickets `ready`, or `/pm-capture` for new ones
   - a blocked ticket with no open blockers, or a ready ticket that looks blocked: its status is stale, run `/pm-lint`
