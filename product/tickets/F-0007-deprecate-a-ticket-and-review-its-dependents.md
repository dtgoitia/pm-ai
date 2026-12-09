---
id: F-0007
title: Deprecate a ticket and review its dependents
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: []
blocks: []
blocked_by: [Q-0002, Q-0003]
supersedes: []
superseded_by: []
---

## Problem

Shipped features get retired and unbuilt ideas get dropped; the reason and the replacement must be recorded, and blocked tickets reconsidered.

## Proposed behaviour

`/pm-deprecate` sets `deprecated_at` with a timestamp, optionally links a replacement (`supersedes` / `superseded_by`), appends a `## Deprecation` section with the rationale, and reviews each dependent: relink, unlink, deprecate too, or keep.

## Acceptance criteria

- [x] F-0007-1: An already deprecated ticket is refused
- [x] F-0007-2: Replacements that are unknown, deprecated, the ticket itself or would close a cycle are refused
- [x] F-0007-3: A missing replacement can be captured on the spot
- [x] F-0007-4: The rationale comes from the user
- [x] F-0007-5: `relink` / `unlink` re-derive the dependent's ready status
- [x] F-0007-6: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
