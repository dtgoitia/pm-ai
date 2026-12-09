---
id: F-0001
title: Scaffold the product directory in a project
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: []
blocks: []
blocked_by: [Q-0006]
supersedes: []
superseded_by: []
---

## Problem

Before using the other skills, a project needs the `product/` structure they expect.

## Proposed behaviour

`/pm-init [TARGET_DIR]` creates `product/vision.md` from a template, `product/tickets/`, `product/decisions/pdrs/` and `product/decisions/adrs/`.

## Acceptance criteria

- [x] F-0001-1: Creates the missing directories and `vision.md`, and lists each path as created or existing
- [x] F-0001-2: Never overwrites an existing `vision.md` unless `--force` is passed
- [x] F-0001-3: Scaffolds into the current directory when no target is given
- [x] F-0001-4: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
