---
id: ADR-0005
title: Run pm-lint checks from an agent Stop hook
question: Q-0010
created_at: 2026-11-15T19:25:01+01:00
---

## Context

Claude Code and Codex both support `UserPromptSubmit` and `Stop` hooks with the same JSON input.

## Decision

- On `UserPromptSubmit`, the hook fingerprints the frontmatter of every ticket and decision.
- On `Stop`, if any fingerprint changed during the turn, it runs the `/pm-lint` checks; on problems it exits 2 so the agent keeps working and runs `/pm-lint`.
- If the agent is already continuing because of a stop hook, it only warns, so it can't loop.
- The hook never changes product files, and ignores projects without a `product/tickets/` up to the git root.

## Consequences

- Snapshots are kept under `${XDG_STATE_HOME:-~/.local/state}/pm-ai/hooks` and cleaned after a week.
- Body-only edits don't trigger the checks.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
