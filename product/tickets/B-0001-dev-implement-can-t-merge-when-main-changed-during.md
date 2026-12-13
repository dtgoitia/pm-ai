---
id: B-0001
title: /dev-implement can't merge when main changed during implementation
type: bug
status: understood
created_at: 2026-12-13T21:43:23+01:00
related_to: [F-0025]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Steps to reproduce

1. Start `/dev-implement` on a ticket.
2. While it runs, use `/pm-refine` on another ticket, which adds untracked/uncommitted files to `main`.
3. When `/dev-implement` reaches the merge, it can't merge into `main`.

## Expected vs. actual behaviour

- **Expected:** the merge goes through, or `/dev-implement` handles the changes on `main` (e.g. merges `main` in first).
- **Actual:** the merge into `main` is blocked.

## Findings

**Divergence.** `/dev-implement`'s last step (`scripts/worktree.py merge`) refuses to squash the branch into `main`, or fails partway through, when other work has left uncommitted changes in `main`'s working tree. The PM skills (`/pm-capture`, `/pm-refine`, `/pm-complete`, `/pm-deprecate`, `/dev-debug`) write to `product/` in that working tree and never commit, so `main` is left dirty whenever one of them runs during an implementation.

**Cause.** `merge()` in `scripts/worktree.py:144-146`:

- It checks `git status --porcelain --untracked-files=no` and refuses if `main` has **uncommitted changes to tracked files**. `/pm-refine` (and `/pm-complete`, `/pm-deprecate`, `/dev-debug`) edit existing tickets in place, so running one during an implementation blocks the merge with "the main working tree has uncommitted changes; commit or stash them first".
- The check ignores **untracked files**, so a new ticket from `/pm-capture` (e.g. this bug's own file) doesn't block the merge, unless the branch adds a file at the same path. Then `git merge --squash` aborts with "untracked working tree files would be overwritten by merge". Because the ID comes from `next_id.py`, a ticket captured on `main` and a ticket created in the worktree (e.g. the fix ticket `/dev-debug` creates) can get the same ID and path.

Reproduced in a scratch repository:
(a) an untracked new file at another path: no refusal, merge succeeds;
(b) an uncommitted edit to a tracked ticket: refused by the guard;
(c) an untracked file at a path the branch adds: `git merge --squash` fails.

The refusal itself is correct: merging over uncommitted work would mix it into the squash commit or overwrite it. What's wrong is that the PM workflow routinely leaves `main` dirty while an implementation runs elsewhere.

## Open questions

- Was there a real conflict with the untracked/uncommitted files, or did the merge refuse only because `main`'s working tree wasn't clean?

## Notes / history
