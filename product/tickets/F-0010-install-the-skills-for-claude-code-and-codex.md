---
id: F-0010
title: Install the skills for Claude Code and Codex
type: feature
status: done
created: 2026-11-15T19:25:01+01:00
completed: 2026-11-15T19:25:01+01:00
related_to: [T-0002]
blocks: []
blocked_by: [Q-0009]
supersedes: []
superseded_by: []
---

## Problem

The skills must be available in every project, for both agents, and stay up to date with the repository.

## Proposed behaviour

`./install.sh` links every skill into `~/.claude/skills` and `~/.agents/skills` and registers the lint hook; `./install.sh --uninstall` removes them.

## Acceptance criteria

- [x] Re-running is safe: correct links are kept, stale links pruned
- [x] Anything that isn't a link into this repository is never touched
- [x] Target directories and settings files can be overridden with environment variables
- [x] Only the pm-lint hook entries are added to or removed from settings files

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
