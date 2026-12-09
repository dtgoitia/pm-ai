---
id: F-0018
title: Drive the implementation loop from the ticket's status
type: feature
status: done
created_at: 2026-11-25T19:45:48+01:00
completed_at: 2026-12-05T23:32:32+01:00
related_to: [F-0005, F-0006, F-0012]
blocks: []
blocked_by: [F-0013, F-0014, F-0015, F-0016, F-0017, F-0022, Q-0016]
supersedes: [F-0019]
superseded_by: []
---

## Problem

Each step of the implementation loop depends on the outcome of the previous one, so the next step should follow from the implementation ticket's status and notes. Today `/pm-next` claims a ticket and implements it directly, and `/pm-complete` closes it; both overlap with the loop.

## Proposed behaviour

`/dev-implement` is the orchestrating skill (PDR-0010, PDR-0011): today's `/pm-next`, renamed, since development skills use the `dev-` prefix.

- **Starting:** picks and claims a ready `feature` or `technical` ticket as today (questions are never picked), creates its worktree and branch (F-0022) and its implementation ticket from the template (F-0012) at `designing_implementation`, and starts `/dev-design`. It no longer implements the product ticket directly.
- **Between steps:** each step skill moves through its own statuses and starts the next step; `/dev-implement` takes over at the `*_verified` statuses:
  - at `implementation_verified`: "No errors found" → `verifying_product`, and starts `/dev-verify-product`; otherwise → `tasking_up`, and starts `/dev-task-up`
  - at `product_verified`: "No errors found" → calls `/pm-complete`, then merges the work (F-0022); otherwise → `designing_implementation`, and starts `/dev-design`
- **Failure limit:** if the same verification fails 3 times in a row, it stops the loop and asks the user. The implementation-verification count resets when the work is handed over to product verification (PDR-0010). The counts live in the implementation ticket's frontmatter: `implementation_verification_failures` and `product_verification_failures` (F-0012).
- **Resuming:** `/dev-implement <ID>` resumes the loop of an `in_progress` ticket from its implementation ticket's status, in its latest worktree, and resets the failure counts, since the user has stepped in. This covers a session that ended mid-loop and continuing after a stop for the user. Without an ID, `/dev-implement` never resumes a loop: it can't tell an abandoned loop from another agent's running one.
- **Completing:** when `/dev-implement` calls `/pm-complete`, product verification's "No errors found" confirms the acceptance criteria, so `/pm-complete` doesn't ask the user; run by hand, it still asks (PDR-0011).

## Acceptance criteria

- [ ] F-0018-1: `README.md` documents `/dev-implement` as the orchestrating skill, and its lifecycle diagram labels the transitions `/dev-implement` makes
- [ ] F-0018-2: `/dev-implement` claims a ready feature or technical ticket, creates its implementation ticket at `designing_implementation` and starts `/dev-design`, without implementing the ticket itself
- [ ] F-0018-3: At `implementation_verified`, "No errors found" moves to `verifying_product` and starts `/dev-verify-product`; otherwise it moves to `tasking_up` and starts `/dev-task-up`
- [ ] F-0018-4: At `product_verified`, "No errors found" calls `/pm-complete` and merges the work; otherwise it moves to `designing_implementation` and starts `/dev-design`
- [ ] F-0018-5: The third failure in a row of the same verification stops the loop and asks the user; the implementation-verification count resets when the work is handed over to product verification
- [ ] F-0018-6: The failure counts are stored in the implementation ticket's frontmatter (`implementation_verification_failures`, `product_verification_failures`)
- [ ] F-0018-7: `/dev-implement <ID>` resumes an `in_progress` ticket's loop from its implementation ticket's status and resets the failure counts; `/dev-implement` without an ID never resumes a loop
- [ ] F-0018-8: `/pm-complete` called by `/dev-implement` doesn't ask the user to confirm the acceptance criteria; run by hand, it still asks
- [ ] F-0018-9: The `pm-next` skill is renamed to `dev-implement`, and `README.md` and the scripts refer to `/dev-implement`; decision records mention `/pm-next` only where they describe how things were before

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history

- 2026-11-25: captured from the user's notes on the implementation workflow.
- 2026-12-05: refined with the user: aligned with PDR-0010 and PDR-0011; merged F-0019 into it (F-0019 deprecated); failure counts stored in the implementation ticket's frontmatter (F-0012 amended); `/pm-next <ID>` resumes a loop explicitly and resets the counts.
- 2026-12-05: renamed with the user: development skills use the `dev-` prefix; `/pm-next` becomes `/dev-implement`, the implement step becomes `/dev-code` and its statuses `coding` / `coded` (PDR-0011).
