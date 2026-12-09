---
id: F-0012
title: Implementation ticket format
type: feature
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-05T20:52:53+01:00
related_to: [F-0018, Q-0011]
blocks: [F-0013, F-0014, F-0016, F-0017]
blocked_by: [Q-0012, Q-0013]
supersedes: []
superseded_by: []
---

## Problem

Turning a product ticket into code needs a working document that bridges the transition from the current implementation to one where the product ticket is satisfied (PDR-0006).

## Proposed behaviour

An implementation ticket, one per product ticket being implemented (PDR-0006), stored at `product/implementations/<product-ticket-id>.md` (ADR-0006). It is ephemeral: deleted once the product ticket is implemented.

- **Metadata:**
  - `product_ticket`: the ID of the product ticket it implements
  - `status`: can take any of the following values:
    - `designing_implementation`
    - `implementation_designed`
    - `tasking_up`
    - `tasked_up`
    - `coding`
    - `coded`
    - `verifying_implementation`
    - `implementation_verified`
    - `verifying_product`
    - `product_verified`

    `verifying_*` means that verification has started; `*_verified` means it is complete, whatever its outcome (PDR-0007).
  - `implementation_verification_failures` / `product_verification_failures`: how many times in a row each verification has failed, starting at 0 (PDR-0010, F-0018)
- **Sections:**
  - **Proposed implementation:** the target state, plus the deterministic checks. Each check is a command that passes when it exits 0 and names the acceptance criterion ID it covers. Every criterion is covered by at least one check, or is marked as not deterministically checkable (PDR-0008).
  - **Tasks:** a numbered checklist (`- [ ] 1. …`). Numbers are never reused (PDR-0009).
  - **Implementation verification notes** / **Product verification notes:** the errors found, or "No errors found". Empty means no outcome has been recorded yet (PDR-0007).

## Acceptance criteria

- [ ] F-0012-1: `README.md` documents the implementation ticket format: location, frontmatter fields and their values, and sections
- [ ] F-0012-2: A template for the implementation ticket exists for the workflow skills to create new ones from
- [ ] F-0012-3: `/pm-lint` flags an implementation ticket whose `product_ticket` doesn't match its file name or doesn't exist, whose `status` isn't one of the ten values, or whose failure counts aren't non-negative integers

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-12-05: amended with the user while refining F-0018: added the two verification failure counts.
- 2026-11-29: refined with the user: aligned with ADR-0006, PDR-0007, PDR-0008 and PDR-0009; acceptance criteria added.
- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-05: renamed with the user: development skills use the `dev-` prefix; `/pm-next` becomes `/dev-implement`, the implement step becomes `/dev-code` and its statuses `coding` / `coded` (PDR-0011).
