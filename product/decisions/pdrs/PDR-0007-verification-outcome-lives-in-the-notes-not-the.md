---
id: PDR-0007
title: Verification outcome lives in the notes, not the status
question: Q-0013
created_at: 2026-11-29T17:41:37+01:00
---

## Context

In the implementation workflow (PDR-0006), `implementation_verified` and `product_verified` can come with verification notes listing errors, so the names could be read as "passed" while they only mean "checked". The next step was decided by whether the notes were empty.

## Decision

- `verifying_implementation` and `verifying_product` mean a verification has **started**. They claim the work, so no other agent picks up the same verification.
- `implementation_verified` and `product_verified` mean the verification is **complete**, whatever its outcome. They don't mean it passed.
- The outcome is in the verification notes (**Implementation verification notes**, **Product verification notes**):
  - the errors found, if any
  - otherwise an explicit "No errors found" message: empty notes mean the verification hasn't recorded an outcome yet, not that it passed

## Consequences

- The next step follows from the `*_verified` status together with its notes (F-0018).
- Both verification skills always write an outcome to their notes (F-0016, F-0017).

## Notes / history

- 2026-11-29: decided with the user, following the implementation ticket lifecycle they added to `README.md`.
