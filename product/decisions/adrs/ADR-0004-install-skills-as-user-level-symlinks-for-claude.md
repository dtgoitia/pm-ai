---
id: ADR-0004
title: Install skills as user-level symlinks for Claude Code and Codex
question: Q-0009
created_at: 2026-11-15T19:25:01+01:00
---

## Context

Claude Code reads user skills from `~/.claude/skills` and Codex from `~/.agents/skills`; both use the same `SKILL.md` format and hook schema.

## Decision

- `install.sh` symlinks each `skills/<name>/` into both agents' user skill directories (overridable with environment variables) and registers the lint hook.
- Skills stay agent-agnostic: no agent-specific tools in `SKILL.md`.
- Scripts resolve their real path through the symlink to find the repository's shared `scripts/` and sibling skills.

## Consequences

- Installation is idempotent; stale links are pruned and foreign files are never touched.
- Skills must keep working when installed (covered by `tests/test_installed_skill_paths.py`).

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
