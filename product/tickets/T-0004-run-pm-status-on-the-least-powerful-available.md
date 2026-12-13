---
id: T-0004
title: Run pm-status on the least powerful available model
type: technical
status: done
created_at: 2026-12-13T11:34:08+01:00
completed_at: 2026-12-13T11:41:19+01:00
related_to: []
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

`/pm-status` is extremely lightweight: a deterministic script groups and sorts the tickets, and the model only formats a short report and suggests a next step. Running it on a more capable model than it needs wastes subscription usage.

## Proposed behaviour

`/pm-status` runs on the least capable model that does this reliably. Currently that is Haiku 5.5, set with `model: claude-haiku-5-5` in `skills/pm-status/SKILL.md`.

The skill expresses the intent through its frontmatter. Whether the Claude Code harness honours that intent in every session type is a harness concern, not this ticket's: if it doesn't, that is a harness bug and not to be fixed here.

## Acceptance criteria

- [ ] T-0004-1: `skills/pm-status/SKILL.md` sets `model: claude-haiku-5-5` in its frontmatter.

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history
