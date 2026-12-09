---
id: F-0017
title: Verify the implementation against the acceptance criteria
type: feature
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-05T22:59:07+01:00
related_to: []
blocks: [F-0018]
blocked_by: [F-0012, F-0021, Q-0015]
supersedes: []
superseded_by: []
---

## Problem

An implementation can match its Proposed implementation and still not satisfy the product ticket.

## Proposed behaviour

`/dev-verify-product` is the "verify product" step of the implementation loop (PDR-0006). It makes sure the current implementation satisfies the product ticket's **acceptance criteria**.

- Runs only on an implementation ticket at `verifying_product`, which `/dev-implement` sets; refuses any other status.
- Goes through every acceptance criterion of the product ticket (PDR-0008):
  - covered by checks: runs them; the criterion is met only if all of them exit 0. A passing check is trusted, not second-guessed.
  - marked as not deterministically checkable: judges the criterion itself, without asking the user.
  - neither covered nor marked: an error, since the design missed it.
- Replaces the **Product verification notes** on every run (PDR-0009):
  - one list item per unmet criterion: its ID, the failing check or the reason it was judged unmet, and what's missing, so design implementation can revise the design from it
  - or "No errors found" when there is none (PDR-0007)
  - followed by the criteria judged rather than checked (PDR-0008). The section is never left empty.
- Changes nothing else: not the code, the tasks, the Proposed implementation, the Implementation verification notes or the product ticket. Doesn't ask the user.
- Moves the implementation ticket to `product_verified` and stops there; `/dev-implement` reads the notes and either ends the loop or sends it back to design (PDR-0010, PDR-0011). The notes are committed with that status change (PDR-0012).

## Acceptance criteria

- [ ] F-0017-1: `/dev-verify-product` is referenced in `README.md`, and the lifecycle diagram labels the step `/dev-verify-product`
- [ ] F-0017-2: `/dev-verify-product` refuses to run on an implementation ticket whose status isn't `verifying_product`
- [ ] F-0017-3: It runs every check and reports each acceptance criterion with a check that doesn't exit 0 as unmet
- [ ] F-0017-4: It judges each criterion marked as not deterministically checkable without asking the user, and lists these criteria in its notes as judged rather than checked
- [ ] F-0017-5: It reports each acceptance criterion that is neither covered by a check nor marked as not deterministically checkable
- [ ] F-0017-6: It replaces the Product verification notes with one list item per unmet criterion (ID, failing check or reason, what's missing), or with "No errors found", followed by the judged criteria; the section is never left empty
- [ ] F-0017-7: It leaves the code, the tasks, the Proposed implementation, the Implementation verification notes and the product ticket unchanged
- [ ] F-0017-8: It moves the implementation ticket to `product_verified` and stops, without starting another step

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-05: refined with the user: named `/pm-verify-product`, runs only as a step of the loop; passing checks are trusted; criteria neither checked nor marked are errors; notes start with the errors or "No errors found", followed by the judged criteria.
- 2026-12-05: renamed with the user: development skills use the `dev-` prefix; `/pm-next` becomes `/dev-implement`, the implement step becomes `/dev-code` and its statuses `coding` / `coded` (PDR-0011).
