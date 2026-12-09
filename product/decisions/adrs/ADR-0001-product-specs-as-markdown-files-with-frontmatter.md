---
id: ADR-0001
title: Product specs as Markdown files with frontmatter in the project repository
question: Q-0006
created_at: 2026-11-15T19:25:01+01:00
---

## Context

The framework targets a solo developer working with coding agents inside a repository.

## Decision

- Everything lives under `product/` in the project: `vision.md`, `tickets/`, `decisions/pdrs/` and `decisions/adrs/`.
- One Markdown file per ticket or decision, with a frontmatter for metadata and a body for prose.
- File names are `<id>-<slug>.md`; the frontmatter `title` is the source of truth and the slug follows it.
- IDs are `F-`, `T-`, `Q-`, `PDR-` and `ADR-` followed by at least four digits, with an independent counter per prefix, computed by scanning existing files.

## Consequences

- History comes from git; no database or service is needed.
- A changed title needs a file rename, done by `/pm-lint`'s `sync_slugs.py`.

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
