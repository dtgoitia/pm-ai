---
id: F-0022
title: Run each implementation in its own worktree
type: feature
status: done
created_at: 2026-12-05T19:12:02+01:00
completed_at: 2026-12-05T23:12:52+01:00
related_to: [F-0015, F-0019, Q-0018]
blocks: [F-0018]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The user needs a trail of what the agent did to debug an implementation whose verification failed, without that trail cluttering the main branch, while several agents may work in the repository at once (PDR-0012).

## Proposed behaviour

- **Claim on the main branch:** `/dev-implement` sets the product ticket to `in_progress` and commits it on the main branch before creating the worktree, so agents in other worktrees see the claim.
- **One worktree and branch per attempt:** `/dev-implement` creates a git worktree at `.worktrees/<product ticket ID>-<n>/` on a new branch `dev/<product ticket ID>-<n>`, where `<n>` is the attempt number (starting at 1), so a later attempt never collides with a kept one. `.worktrees/` is listed in `.git/info/exclude`, so ignoring it needs no commit.
- **The loop runs in that worktree:** the implementation ticket is created there, and every implementation ticket status change is committed on the branch, together with what the step just wrote.
- **When both verifications pass**, `/dev-implement`:
  - merges the main branch into the development branch and runs every check again, so the result is verified against the current main branch
  - squashes the branch's commits into one and merges it into the main branch; that commit marks the product ticket done and deletes the implementation ticket
  - removes the worktree and deletes the branch
- **When it can't finish** (a merge conflict, a check failing after merging the main branch, or any other stop for the user: PDR-0010, F-0015), the loop stops and asks the user, and the worktree and branch are kept for inspection.
- **When `/dev-design` sends the product ticket back to `clarifying`:** the product ticket's change (status and open questions) is committed on the main branch; the worktree and branch are kept, and the next attempt uses `<n>+1`.
- Kept worktrees and branches are never deleted automatically; cleaning them up is left to the user.

## Acceptance criteria

- [ ] F-0022-1: The worktree and branch conventions (location, naming, when they are kept or removed) are documented in `README.md`
- [ ] F-0022-2: `/dev-implement` commits the product ticket's `in_progress` claim on the main branch before creating the worktree
- [ ] F-0022-3: `/dev-implement` creates the worktree at `.worktrees/<product ticket ID>-<n>/` on a new branch `dev/<product ticket ID>-<n>`, with `<n>` one higher than the highest existing attempt for that ticket
- [ ] F-0022-4: `.worktrees/` is listed in `.git/info/exclude`
- [ ] F-0022-5: Every implementation ticket status change is committed on the development branch, together with the files the step changed
- [ ] F-0022-6: When both verifications pass, the main branch is merged into the development branch and every check is run again before merging back
- [ ] F-0022-7: The development branch reaches the main branch as a single squashed commit, which marks the product ticket done and deletes the implementation ticket
- [ ] F-0022-8: After a successful merge, the worktree is removed and the branch deleted
- [ ] F-0022-9: On a merge conflict, a failing check after merging the main branch, or any other stop for the user, the loop stops and the worktree and branch are kept
- [ ] F-0022-10: When the product ticket goes back to `clarifying`, its change is committed on the main branch, and the worktree and branch are kept

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-12-05: captured with the user while refining F-0015.
- 2026-12-05: refined with the user: claim committed on the main branch; one worktree and branch per attempt under `.worktrees/`, ignored through `.git/info/exclude`; main merged in and checks rerun before the squash merge; worktree and branch kept whenever the loop doesn't finish, cleanup left to the user.
- 2026-12-05: renamed with the user: development skills use the `dev-` prefix; `/pm-next` becomes `/dev-implement`, the implement step becomes `/dev-code` and its statuses `coding` / `coded` (PDR-0011).
