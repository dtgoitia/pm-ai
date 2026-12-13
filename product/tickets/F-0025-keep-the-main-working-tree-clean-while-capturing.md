---
id: F-0025
title: Keep the main working tree clean while capturing and refining tickets
type: feature
status: idea
created_at: 2026-12-13T21:48:47+01:00
related_to: [B-0001]
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The PM skills (`/pm-capture`, `/pm-refine`, `/pm-complete`, `/pm-deprecate`, `/dev-debug`) write to `product/` in `main`'s working tree and never commit. When `/dev-implement` runs at the same time, it can't merge its work into `main` (B-0001): uncommitted edits to existing tickets make it refuse, and a new untracked ticket can collide with a file the branch adds (both can be given the same next ID).

Two options:

- capture and refine in a separate worktree, and merge into `main` once the ticket is ready, so `main` is always clean;
- have the PM skills commit their changes directly to `main`.

## Proposed behaviour

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history
