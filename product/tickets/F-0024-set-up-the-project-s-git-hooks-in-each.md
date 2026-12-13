---
id: F-0024
title: Set up the project's git hooks in each implementation worktree
type: feature
status: idea
created_at: 2026-12-13T15:03:43+01:00
related_to: [F-0022, F-0025]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

Git hooks don't run in the worktrees made by `worktree.py start`. In the reported project, the dev shell (Nix) generates the hook config and git ignores it, so the new worktree didn't have one. None of the branch commits went through the hooks.

The first squash commit on main was then rejected because prettier reformatted `test/grammar.test.ts`. The user discarded that uncommitted squash on main, committed the formatting fix on the branch, and the merge went through.

## Proposed behaviour

`worktree.py start` sets up the project's git hooks in each worktree it creates, so the problems the hooks catch show up on the branch, before the merge into main.

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

- How to set up the hooks for any project: for example, rerun the project's hook setup, or copy or link the main checkout's hook config.

## Notes / history
