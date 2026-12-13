---
id: B-0002
title: Commands after pm_run.py close fail because it removes the current directory
type: bug
status: understood
created_at: 2026-12-13T22:55:40+01:00
related_to: [F-0028]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Steps to reproduce

1. Run a PM skill (e.g. `/pm-capture`): it opens a run and `cd`s into its worktree (`.worktrees/pm-capture-<n>`), as SKILL.md says.
2. At the end, run `pm_run.py close` from that worktree, as SKILL.md says (`close` only works from inside the run's worktree).
3. Run any other command in the same shell after it, e.g. `pm_run.py close && git log` or the `cd` back to the project root in a later call.

## Expected vs. actual behaviour

- **Expected:** after `close`, the shell is somewhere that still exists (or the skill tells the agent how to get back to the project root), and later commands run normally.
- **Actual:** `close` succeeds (one commit on `main`, worktree and branch removed), but it deleted the directory the shell is in. The next command fails with `pwd: error retrieving current directory: getcwd: cannot access parent directories: No such file or directory` and exit code 1, so the agent sees an error after a successful close. In Claude Code, the next tool call is refused because the working directory no longer exists, and has to be re-issued.

## Findings

**Divergence.** `pm_run.py close` succeeds (exit 0, one commit on `main`, worktree and branch removed), but it deletes the directory the shell is in. Any later command that needs the current directory fails: `git log` exits 128 with `fatal: Unable to read current working directory`, and the harness's own `pwd` after the call fails (the exit 1 reported). In Claude Code, the next tool call is refused because its working directory no longer exists. `cd` to an absolute path still works from the deleted directory, so the shell can recover, but nothing sets that up.

**Cause.**

- `close_run()` in `scripts/pm_run.py:225-229` finds the run from the current directory: `current_run(cwd)` (`scripts/pm_run.py:146-152`) refuses anywhere but inside the run's worktree. So `close` must run from the very directory that `git worktree remove` deletes (`scripts/pm_run.py:260`).
- The "Close the run" step of the seven SKILL.md files (`pm-capture`, `pm-refine`, `pm-complete`, `pm-deprecate`, `dev-debug`, `pm-lint`, `pm-semantic-lint`; e.g. `skills/pm-capture/SKILL.md:79`) tells the agent to `cd` back to the project root *after* `close`, as a separate action, by which time the shell is in a deleted directory.
- `close`'s JSON output doesn't include the project root (the main working tree) to go back to, so the agent has to remember it.

Reproduced in a scratch repository: open a capture run, write a ticket in its worktree, and run `pm_run.py close; git log` there. `close` exits 0, then `git log` exits 128, and a later `cd <absolute path>` works.

## Open questions

## Notes / history

- 2026-12-13: seen while capturing F-0027 and this bug, the first runs after F-0025 shipped.
