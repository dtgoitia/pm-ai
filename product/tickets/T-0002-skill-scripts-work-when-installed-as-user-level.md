---
id: T-0002
title: Skill scripts work when installed as user-level skills
type: technical
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-21T18:04:02+01:00
related_to: [F-0010]
blocks: []
blocked_by: [Q-0009]
supersedes: []
superseded_by: []
---

## Problem

Installed skills are symlinks in the agents' skill directories, and `SKILL.md` refers to scripts relative to the skill's own directory, so shared scripts must be reachable from there.

## Proposed behaviour

Every script referenced by a `SKILL.md` exists inside the skill (a thin wrapper when it is shared) and resolves the repository's `scripts/` through its real path.

## Acceptance criteria

- [x] T-0002-1: Every script path in a `SKILL.md` resolves from the installed skill directory
- [x] T-0002-2: Shared scripts are found through symlinks
- [x] T-0002-3: Covered by `tests/test_installed_skill_paths.py`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
