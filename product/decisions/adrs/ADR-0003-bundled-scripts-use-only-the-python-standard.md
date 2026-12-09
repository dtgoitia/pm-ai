---
id: ADR-0003
title: Bundled scripts use only the Python standard library
question: Q-0008
created_at: 2026-11-15T19:25:01+01:00
---

## Context

The scripts are run with whatever `python3` is on the agent's path.

## Decision

- Scripts depend on the Python standard library only (`dependencies = []` in `pyproject.toml`); the frontmatter is parsed by a minimal in-house parser instead of a YAML library.
- Development tools (pytest, ruff, ty) are dev-only dependencies managed by uv and Nix.

## Consequences

- Only the frontmatter subset written by the skills is supported (`key: value`, inline and block lists).
- `pyproject.toml` requires Python 3.14.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
