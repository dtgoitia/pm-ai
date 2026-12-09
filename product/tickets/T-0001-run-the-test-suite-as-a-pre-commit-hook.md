---
id: T-0001
title: Run the test suite as a pre-commit hook
type: technical
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: []
blocks: []
blocked_by: [Q-0008]
supersedes: []
superseded_by: []
---

## Problem

The scripts carry the deterministic part of the workflow; regressions in them silently corrupt users' product files.

## Proposed behaviour

Every script and the hook have pytest tests under `tests/`. A Nix flake provides the dev shell and pre-commit hooks (pytest, markdownlint, alejandra), also run by `nix flake check`.

## Acceptance criteria

- [x] T-0001-1: Tests cover each skill's scripts, the shared scripts and the hook
- [x] T-0001-2: Pre-commit runs pytest with a Nix-provided Python
- [x] T-0001-3: Markdown and Nix files are formatted and linted on commit

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
