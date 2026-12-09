---
id: F-0010
title: Install the skills for Claude Code and Codex
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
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

- [x] F-0010-1: Re-running is safe: correct links are kept, stale links pruned
- [x] F-0010-2: Anything that isn't a link into this repository is never touched
- [x] F-0010-3: Target directories and settings files can be overridden with environment variables
- [x] F-0010-4: Only the pm-lint hook entries are added to or removed from settings files

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
