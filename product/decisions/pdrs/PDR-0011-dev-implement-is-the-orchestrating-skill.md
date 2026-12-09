---
id: PDR-0011
title: dev-implement is the orchestrating skill
question: Q-0017
created_at: 2026-12-03T21:19:12+01:00
---

## Context

Today `/pm-next` claims a ready ticket and implements it directly, overlapping with the implement skill; the implementation loop ends by marking the product ticket done, overlapping with `/pm-complete`. PDR-0010 introduces an orchestrating skill that drives the loop, and leaves two hand-over points to this question: starting the loop on a ready product ticket, and completing the product ticket once the loop ends.

## Decision

- **`/dev-implement` is the orchestrating skill** of PDR-0010. No separate skill drives the loop.
- **Development skills use the `dev-` prefix; product-management skills keep `pm-`.** `/pm-next` is renamed to `/dev-implement`, and the steps are `/dev-design`, `/dev-task-up`, `/dev-code`, `/dev-verify-implementation` and `/dev-verify-product`. The code step's statuses are `coding` and `coded`, so no step shares its name with the whole implementation workflow.
- **It starts the loop.** It picks and claims a ready product ticket as today (`in_progress`), then creates its implementation ticket at `designing_implementation`. It no longer implements the product ticket directly.
- **The product ticket stays `in_progress` for the whole loop.** The implementation ticket carries the loop's statuses.
- **It ends the loop.** When product verification finds no errors, `/dev-implement` calls `/pm-complete` to mark the product ticket done, then deletes the implementation ticket.
- **When `/dev-implement` calls `/pm-complete`, product verification's "No errors found" confirms the acceptance criteria**, so `/pm-complete` doesn't ask the user again. Run by hand, `/pm-complete` still asks.
- **`feature` and `technical` tickets both go through the implementation workflow.** Questions are still never picked.

## Consequences

- F-0018 (driving the loop) turns `/pm-next` into `/dev-implement`, rather than adding a new skill.
- F-0019 covers the changes to `/pm-next` (no more direct implementation) and to `/pm-complete` (skipping the user's confirmation when `/pm-next` calls it). It may overlap with F-0018 enough to be merged into it.
- F-0005's "Suggests `/pm-complete` instead of marking the ticket done itself" no longer applies once F-0019 ships.
- In the README lifecycle diagram, `ready → designing_implementation` is labelled `/dev-implement`, and `product_verified → done` is labelled `/pm-complete` (called by `/dev-implement`).

## Notes / history

- 2026-12-03: decided with the user while refining Q-0017.
- 2026-12-05: amended with the user: renamed `/pm-next` to `/dev-implement`, with the `dev-` prefix for development skills and the code step (`/dev-code`, `coding` / `coded`).
