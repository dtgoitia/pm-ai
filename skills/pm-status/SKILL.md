---
name: pm-status
description: Show which product tickets are ready to be picked up, in progress, blocked (and by what), which bugs wait to be debugged, which tickets still need refinement, and the PM skill runs left open. Read-only. Use when the user runs /pm-status or asks for the status of the product tickets, what's ready, what's being worked on, or what's blocked.
model: claude-haiku-5-5
---

# pm-status

Reports the tickets in `product/tickets/` that are ready, in progress, blocked, the bugs waiting to be debugged, the tickets that still need refinement, and the PM skill runs left open in their own worktrees. It never changes any file. Run the bundled script (path relative to this skill's base directory) from the project root; pass `--product-dir <path>` if the product directory isn't `./product`.

## Steps

1. **Get the report.**

   ```bash
   python3 <skill-base-dir>/scripts/status.py
   ```

   It prints JSON with six groups: five built from each ticket's `status` field as written, and the PM runs:
   - `ready`: `ready` tickets, already in the order `/dev-implement` picks them (most open work unblocked first, then oldest, then lowest ID). `unblocks` lists the open tickets each one unblocks.
   - `in_progress`: `in_progress` tickets, and bugs being investigated (`debugging`).
   - `blocked`: `ready_but_blocked` tickets, with their `open_blockers` (ID, title, type, status).
   - `to_debug`: `reported` bugs, in the same order as `ready`, so the first one is the next to investigate with `/dev-debug`. `unblocks` lists the open tickets each one unblocks.
   - `needs_refinement`: `idea` and `clarifying` tickets of any type, with their `status`, in the same order as `ready`, so the first one is the one whose refinement gets the most work ready. `unblocks` lists the open tickets each one unblocks.
   - `pm_runs`: every worktree a PM skill run opened (`/pm-capture`, `/pm-refine`, `/pm-complete`, `/pm-deprecate`, `/dev-debug`, `/pm-lint`, `/pm-semantic-lint`), oldest first, with its `ticket` (null for a capture that hadn't got its ID yet), `skill`, `worktree` and `branch`. Each one is either running in another session or was interrupted (the session closed, a crash) before it could merge.

   Keep the order and grouping the script gives; don't re-sort or regroup tickets by hand.

2. **Show it** as five short sections, **Ready**, **In progress**, **Blocked**, **To debug** and **Needs refinement**, one line per ticket: ID, title and type. Say "none" for an empty section. Then, only when `pm_runs` isn't empty, a **PM runs** section, one line per run: its ticket, skill and worktree path. Add:
   - **Ready:** the number of tickets it unblocks, when there are any. Mark questions: people answer them (recorded with `/pm-complete`), so `/dev-implement` never picks them, even when they're first.
   - **Blocked:** its open blockers (ID, title, status).
   - **In progress:** mark bugs (`debugging`): `/dev-debug <ID>` resumes them.
   - **To debug:** the number of tickets it unblocks, when there are any.
   - **Needs refinement:** its status (`idea` or `clarifying`), and the number of tickets it unblocks, when there are any.
   - **PM runs:** that each run is going on in another session or was interrupted. An interrupted one resumes by running the same skill on its ticket (e.g. `/pm-refine <ID>`), which reopens its worktree. One without a ticket is merged into the main branch by running `python3 <skill-base-dir>/../pm-capture/scripts/pm_run.py close` from its worktree.

3. **Suggest a next step**, briefly, from what the report shows:
   - a ready feature or technical ticket: `/dev-implement` picks the first one
   - a ready question, especially one blocking other tickets: answer it and record the decision with `/pm-complete <ID>`
   - a bug in **To debug**: `/dev-debug <ID>` with the first one
   - nothing ready or in progress: `/pm-refine <ID>` with the first ticket in **Needs refinement**, or `/pm-capture` for new ones when it's empty
   - a blocked ticket with no open blockers, or a ready ticket that looks blocked: its status is stale, run `/pm-lint`
