---
id: F-0028
title: End a PM run back in the project root
type: feature
status: in_progress
created_at: 2026-12-13T22:57:02+01:00
related_to: [B-0002]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

Every PM skill run ends with `pm_run.py close`, which can only run from inside the run's worktree and then deletes it (B-0002). The shell is left in a deleted directory: the next command fails (a `getcwd` error, exit code 1 after a successful close, and in Claude Code a refused tool call), and SKILL.md's "`cd` back to the project root" comes too late. The user sees an error at the end of every PM skill run that actually succeeded.

## Proposed behaviour

- `pm_run.py close` takes the run to close as an argument: the worktree path that `open` printed. Run from the project root with it, `close` does what it does today: commit, renumber, merge, squash onto `main`, and remove the worktree and branch.
- Run without an argument from inside the run's worktree, `close` still works as it does now.
- The "Close the run" step of the seven SKILL.md files (`pm-capture`, `pm-refine`, `pm-complete`, `pm-deprecate`, `dev-debug`, `pm-lint`, `pm-semantic-lint`) says to `cd` back to the project root first, then run `close <worktree>`. The shell is never in the directory being removed.
- `/pm-status`'s hint for merging a leftover run that has no ticket uses the same form: `close <worktree>`, from the project root.

## Acceptance criteria

- [ ] F-0028-1: Run from the project root, `pm_run.py close <worktree>` closes that run (one commit on `main`, its worktree and branch removed), and the shell's current directory still exists afterwards.
- [ ] F-0028-2: `pm_run.py close` with no argument, run from inside the run's worktree, still closes it as before.
- [ ] F-0028-3: `pm_run.py close <path>` refuses and changes nothing when the path isn't a PM worktree, for example an implementation worktree or the main working tree.
- [ ] F-0028-4: In each of the seven SKILL.md files, the "Close the run" step `cd`s back to the project root before running `close <worktree>`.
- [ ] F-0028-5: `/pm-status`'s instruction for closing a leftover run without a ticket runs `close <worktree>` from the project root.

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-12-13: refined with the user. Chose closing from the project root over chaining `close; cd <root>` in one command (fragile, every agent must get it right) and over making `close` refuse from inside the worktree (breaks the current way of closing).
