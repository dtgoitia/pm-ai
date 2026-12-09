---
id: F-0020
title: Show which tickets need refinement
type: feature
status: done
created_at: 2026-11-25T20:27:47+01:00
completed_at: 2026-12-05T23:46:25+01:00
related_to: []
blocks: []
blocked_by: []
supersedes: []
superseded_by: []
---

## Problem

There is no way to tell which tickets still need further refinement before they can be implemented, nor which one to refine first.

## Proposed behaviour

Tickets need refinement when their status is `idea` or `clarifying`, whatever their type.

- `/pm-status` shows them in a fourth section, **Needs refinement**, next to Ready, In progress and Blocked: ID, title, type, status, and how many open tickets each one unblocks.
- They are listed in the order ready tickets are picked for development (PDR-0004): most open work unblocked first, then oldest, then lowest ID, computed by the bundled script, so refining in that order gets the most work ready soonest.
- `/pm-refine` without an ID shows the same list and suggests the first ticket, instead of listing tickets by hand.
- When nothing is ready or in progress, `/pm-status` suggests `/pm-refine <ID>` for the first ticket that needs refinement.

## Acceptance criteria

- [ ] F-0020-1: `/pm-status` shows a "Needs refinement" section listing every `idea` and `clarifying` ticket of any type (ID, title, type, status), or "none"
- [ ] F-0020-2: The bundled status script orders that section like ready tickets are picked for development (most open tickets unblocked, then oldest `created_at`, then lowest ID), and gives each ticket's count of open tickets it unblocks
- [ ] F-0020-3: `/pm-refine` without an ID lists the same tickets in the same order and suggests the first one
- [ ] F-0020-4: When nothing is ready or in progress, `/pm-status` suggests `/pm-refine` with the first ticket that needs refinement
- [ ] F-0020-5: `README.md` mentions the "Needs refinement" section of `/pm-status`

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-12-05: refined with the user: a "Needs refinement" section in `/pm-status`, in `/pm-next`'s pick order, shared with `/pm-refine` when run without an ID.
- 2026-12-05: `/pm-next`'s pick order referred to as the development pick order (PDR-0004), since `/pm-next` is being renamed to `/dev-implement` (PDR-0011).
