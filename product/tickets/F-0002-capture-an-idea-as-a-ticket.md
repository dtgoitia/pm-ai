---
id: F-0002
title: Capture an idea as a ticket
type: feature
status: done
created_at: 2026-11-15T19:25:01+01:00
completed_at: 2026-11-15T19:25:01+01:00
related_to: []
blocks: []
blocked_by: [Q-0001, Q-0006]
supersedes: []
superseded_by: []
---

## Problem

Raw ideas get lost unless they are recorded in a consistent, typed format.

## Proposed behaviour

`/pm-capture` takes the idea in the user's words, agrees its type and title with the user, gets the next free ID and file name from a script, and writes the ticket from the template with `status: idea`.

## Acceptance criteria

- [x] F-0002-1: The type is confirmed by the user before the ticket is created
- [x] F-0002-2: The ID is the next free one for its prefix, scanning file names and frontmatter
- [x] F-0002-3: The file is `<id>-<slug>.md` and uses the ticket template verbatim
- [x] F-0002-4: Only what the user said is written; nothing is invented
- [x] F-0002-5: Suggests `/pm-init` when `product/` doesn't exist
- [x] F-0002-6: The skill is referenced in `README.md`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: backfilled from the implementation at commit 9f29fd1 (the skills predate the product directory).
