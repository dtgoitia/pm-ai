---
id: F-0021
title: Give each acceptance criterion an ID
type: feature
status: done
created_at: 2026-11-29T20:18:07+01:00
completed_at: 2026-12-05T21:09:35+01:00
related_to: [Q-0015]
blocks: [F-0013, F-0017]
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

The checks in an implementation's Proposed implementation must name the acceptance criterion they cover (PDR-0008), but acceptance criteria have no IDs for them to point to.

## Proposed behaviour

Every acceptance criterion of a feature or technical ticket has an ID: the ticket's ID and an incremental integer, joined by a hyphen (e.g. `F-0012-1`) (PDR-0008).

- The ID comes first in the item, right after the checkbox: `- [ ] F-0012-1: The skill is referenced in README.md`.
- IDs are stable: deleting or reordering criteria doesn't change the other IDs. A new criterion takes the highest number in the ticket + 1, so a number is reused only if the highest-numbered criterion was deleted. We accept that case.
- Question tickets don't get criterion IDs, for the moment.
- A bundled script numbers any criterion that has no ID. `/pm-refine` runs it, and so does `/pm-capture` when it writes criteria.
- `/pm-lint` flags missing IDs, duplicate IDs and IDs whose prefix isn't the ticket's own ID.
- Existing tickets get their IDs backfilled.

## Acceptance criteria

- [ ] F-0021-1: Each acceptance criterion of a feature or technical ticket is written as `- [ ] <ticket ID>-<n>: <criterion>` (checked ones as `- [x] …`)
- [ ] F-0021-2: A bundled script gives every unnumbered criterion of a feature or technical ticket the next ID, starting at the highest number in the ticket + 1, and leaves existing IDs unchanged
- [ ] F-0021-3: Deleting or reordering criteria and running the script again doesn't change the remaining criteria's IDs
- [ ] F-0021-4: The script leaves the criteria of question tickets unnumbered
- [ ] F-0021-5: `/pm-refine` and `/pm-capture` run the script after writing acceptance criteria
- [ ] F-0021-6: `/pm-lint` flags any criterion in a feature or technical ticket that has no ID, an ID used twice in the same ticket, or an ID with another ticket's prefix
- [ ] F-0021-7: Every existing feature and technical ticket has its criteria numbered

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-29: captured with the user while refining Q-0015.
- 2026-11-29: refined with the user: ID placed after the checkbox, assigned by a bundled script; numbering continues from the highest ID present, so the highest-numbered criterion's number may be reused after deletion (relaxes PDR-0008's "never reused").
