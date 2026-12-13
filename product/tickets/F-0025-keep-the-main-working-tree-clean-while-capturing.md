---
id: F-0025
title: Keep the main working tree clean while capturing and refining tickets
type: feature
status: done
created_at: 2026-12-13T21:48:47+01:00
completed_at: 2026-12-13T22:21:59+01:00
related_to: [B-0001, F-0024]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The PM skills (`/pm-capture`, `/pm-refine`, `/pm-complete`, `/pm-deprecate`, `/dev-debug`, and `/pm-lint` and `/pm-semantic-lint` when they write fixes) write to `product/` in `main`'s working tree and never commit. When `/dev-implement` runs at the same time, it can't merge its work into `main` (B-0001): uncommitted edits to existing tickets make it refuse, and a new untracked ticket can collide with a file the branch adds (both can be given the same next ID).

## Proposed behaviour

- Each run of a PM skill that writes to `product/` (`/pm-capture`, `/pm-refine`, `/pm-complete`, `/pm-deprecate`, `/dev-debug`, and `/pm-lint` and `/pm-semantic-lint` when they write fixes) works in its own worktree and branch, never in `main`'s working tree. A run that only checks and changes nothing (such as `/pm-lint` from the stop hook) needs no worktree.
- When the run ends, finished or stopped partway by the user, its changes are squashed into one commit on `main`, and its worktree and branch are removed. A ticket left partway stays `clarifying` with its open questions, and is resumed with `/pm-refine <ID>` as today.
- If a run is interrupted before it ends (the session closed, a crash), its worktree is kept. `/pm-status` lists it, and running the skill again on the same ticket resumes in that worktree.
- When the work is merged into `main`, a ticket it created whose ID is already taken on `main` gets the next free ID. Its file name and the references to it in the merged changes are updated to match.
- `/pm-complete` run by `/dev-implement` inside its implementation worktree keeps working there, since that is already isolated.

## Acceptance criteria

- [ ] F-0025-1: Running `/pm-capture`, `/pm-refine`, `/pm-complete`, `/pm-deprecate`, `/dev-debug`, or `/pm-lint` or `/pm-semantic-lint` writing fixes, leaves no uncommitted or untracked changes in `main`'s working tree, during the run or after it.
- [ ] F-0025-2: When a run ends, its changes are one new commit on `main`, and its worktree and branch no longer exist.
- [ ] F-0025-3: A `/pm-refine` run stopped partway is merged with the ticket `clarifying` and its open questions listed, and `/pm-refine <ID>` resumes it.
- [ ] F-0025-4: `/pm-status` lists every PM worktree left by an interrupted run, with its ticket and path.
- [ ] F-0025-5: Running a PM skill on a ticket with a leftover PM worktree resumes in that worktree.
- [ ] F-0025-6: A ticket created in a PM worktree whose ID is taken on `main` by the time it merges gets the next free ID, with its file name and references updated.
- [ ] F-0025-7: `/dev-implement` can merge into `main` while a PM skill run is in progress (the B-0001 scenario).
- [ ] F-0025-8: `/pm-complete` run by `/dev-implement` still works inside the implementation worktree.

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-12-13: refined with the user. Chose a worktree per PM skill run over committing PM changes straight to `main`, because a commit at the end leaves `main` dirty during a long run. Work merges when the run ends rather than when the ticket is ready, so new tickets show up on `main` right away. Duplicate IDs across worktrees are in scope.
