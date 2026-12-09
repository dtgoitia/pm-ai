---
id: PDR-0012
title: Each implementation runs in its own worktree, leaving a commit trail
question: Q-0018
created_at: 2026-12-05T19:12:02+01:00
---

## Context

The implementation loop (PDR-0010) runs by itself, possibly across sessions. When a verification fails and the loop needs human inspection, the user needs a trail of what the agent did to debug the implementation.

## Decision

- **Each implementation ticket runs in its own git worktree, on its own development branch**, both created by `/dev-implement` when it starts the loop. The worktree lets several agents work in the repository at the same time; the branch is there for ergonomics.
- **The loop commits to that branch, from its worktree:**
  - every implementation ticket status change is a commit, together with what the step just wrote (e.g. the Proposed implementation is committed with the change to `implementation_designed`)
  - for each task, one commit once the task's tests are written (skipped when the task can't be tested), and another once the implementation makes them pass
  - both task commits carry the task's ID for traceability
- **When both verifications pass**, all commits on the branch are squashed into one, merged into the main branch, and the worktree and the development branch are deleted.
- The commit trail exists only for human inspection of failed verifications; it doesn't reach the main branch.

## Consequences

- F-0022 delivers the worktree, the branch and their lifecycle in `/dev-implement`, and commits every implementation ticket status change.
- "Code" (F-0015) writes and commits each task's tests before its implementation, so each task carries its own tests: tests first applies within a task (PDR-0008).
- Left open in F-0022: what happens on a merge conflict or when the main branch has moved on, and what happens to the worktree and branch when the product ticket goes back to `clarifying` or the loop stops for the user.

## Notes / history

- 2026-12-05: decided with the user while refining F-0015.
- 2026-12-05: amended with the user: `/pm-next` renamed to `/dev-implement`, and the implement step to code (PDR-0011).
