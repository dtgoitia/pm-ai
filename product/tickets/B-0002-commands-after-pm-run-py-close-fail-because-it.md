---
id: B-0002
title: Commands after pm_run.py close fail because it removes the current directory
type: bug
status: reported
created_at: 2026-12-13T22:55:40+01:00
related_to: []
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

<!-- written by /dev-debug: the divergence and what causes it -->

## Open questions

## Notes / history

- 2026-12-13: seen while capturing F-0027 and this bug, the first runs after F-0025 shipped.
