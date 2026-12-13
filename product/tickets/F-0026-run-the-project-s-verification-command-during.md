---
id: F-0026
title: Run the project's verification command during implementation verification
type: feature
status: idea
created_at: 2026-12-13T22:01:30+01:00
related_to: []
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The implementation loop only runs the checks of the ticket being implemented. `/dev-code` runs each task's tests, and verify implementation, verify product and `worktree.py integrate` run the checks in that ticket's Proposed implementation (PDR-0008). Nothing runs the project's other checks, so a change can break one that belongs to another ticket and still pass both verifications and merge.

Some project checks are also too slow or heavy to run on every task during development, for example a check that builds the git hooks in the Nix sandbox. Still, they must run before the work is merged.

Seen in vscode-ledger: F-0001 added imports that broke the type-check hook in the Nix sandbox, which is that project's T-0001-4 check. That check is a slow Nix build outside `npm test`, and no check of F-0001 ran it, so the regression merged unnoticed. It was only found while implementing a later ticket (vscode-ledger B-0001).

## Proposed behaviour

A project can declare one verification command: its full, possibly slow, set of checks. The implementation loop runs it during implementation verification and when the main branch is merged in before completing, on top of the ticket's own checks. A failure is a misalignment, like a failing check, so the loop goes back to task up. Development (`/dev-code`, each task's checks) never runs it.

## Acceptance criteria

## Open questions

<!-- what keeps this ticket at "clarifying" -->

- Where and how does a project declare its verification command, and what happens when it declares none?
- Does verify product also run it, or only verify implementation and `integrate`?

## Notes / history

- 2026-12-13: captured from vscode-ledger, while refining its T-0003 (B-0001): the user chose a project-wide verification command run by the loop over a git pre-push hook, CI, or having each design include the slow check.
