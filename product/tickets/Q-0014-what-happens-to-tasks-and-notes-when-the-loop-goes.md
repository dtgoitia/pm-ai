---
id: Q-0014
title: What happens to tasks and notes when the loop goes back?
type: question
status: idea
created: 2026-11-25T19:45:48+01:00
related_to: []
blocks: [F-0014]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

When verification sends the loop back, the implementation ticket already holds tasks, a proposed implementation and notes. The workflow decides by whether the notes are empty, so stale notes would break it.

## Proposed behaviour

To decide:

- Does task-up append tasks (continuing the numbering) or replace them?
- Does design implementation overwrite the proposed implementation?
- Who clears the verification notes, and when?
- Is "empty" judged on the section body, or on a frontmatter field?

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
