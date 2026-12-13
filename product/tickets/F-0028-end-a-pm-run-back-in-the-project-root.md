---
id: F-0028
title: End a PM run back in the project root
type: feature
status: idea
created_at: 2026-12-13T22:57:02+01:00
related_to: [B-0002]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

Every PM skill run ends with `pm_run.py close`, which can only run from inside the run's worktree and then deletes it (B-0002). The shell is left in a deleted directory: the next command fails (a `getcwd` error, exit code 1 after a successful close, and in Claude Code a refused tool call), and SKILL.md's "`cd` back to the project root" comes too late. The user sees an error at the end of every PM skill run that actually succeeded.

## Proposed behaviour

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history
