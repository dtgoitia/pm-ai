---
id: F-0023
title: Capture a bug as a ticket
type: feature
status: done
created_at: 2026-12-12T21:11:20+01:00
completed_at: 2026-12-13T21:30:45+01:00
related_to: [Q-0001]
blocks: []
blocked_by: [Q-0019]
supersedes: []
superseded_by: []
---

## Problem

When the system behaves differently from what's expected, there's no way to record the divergence, find out what causes it, and track the fix that follows.

Keeping that record also matters over time: analysing the recorded bugs together can reveal patterns, for example a common kind of bug that could be attributed to the pm-ai framework itself. Some other pattern, or none, may turn up, but without a record of the bugs that analysis can't be done at all.

## Proposed behaviour

- A bug is captured as a ticket of its own type, `bug` (`B-nnnn`), alongside feature, technical and question tickets (PDR-0013).
- A bug ticket has these sections: **Steps to reproduce**, **Expected vs. actual behaviour**, **Findings**, **Open questions** and **Notes / history**. It has no Problem, Proposed behaviour or Acceptance criteria section: Expected vs. actual already says what is wrong, and a bug ticket is never implemented.
- A bug ticket is not implemented. Its purpose is to:
  1. understand why the behaviour is not the expected one;
  2. document the learnings (the behaviour divergence and what causes it) in the bug ticket itself;
  3. create a ticket to correct the divergence (the fix ticket), linked to the bug ticket through `related_to`.
- The fix ticket follows the usual development loop (`/dev-implement`). The bug ticket stays as a historical record of the divergence, which can later be used to detect frequent and similar divergences and to run analyses that improve the pm-ai framework.
- The fix ticket is a feature ticket when the divergence is user-visible, and a technical ticket when it is non-functional (e.g. performance, security).
- A new skill, `/dev-debug`, investigates a bug: it finds why the behaviour diverges, writes the learnings into the bug ticket's **Findings** section, and creates the fix ticket linked through `related_to`.
- A bug ticket has its own statuses, plus `deprecated` from any status as for other tickets:
  1. `reported`: the bug is reported/captured;
  2. `debugging`: the bug is being investigated;
  3. `understood`: the bug's cause is understood and documented in **Findings**, and the fix ticket exists. This is the bug ticket's final status, even if the fix isn't built yet.
- `/pm-status` lists bugs waiting for investigation, in the same order as other tickets (PDR-0004: most open work unblocked first, then oldest, then lowest ID), so the first one is the next to investigate.

## Acceptance criteria

- [ ] F-0023-1: `/pm-capture` offers `bug` as a type and creates a `B-nnnn` ticket with status `reported`.
- [ ] F-0023-2: A new bug ticket has these sections: Steps to reproduce, Expected vs. actual behaviour, Findings, Open questions, Notes / history. It has no Problem, Proposed behaviour or Acceptance criteria section.
- [ ] F-0023-3: `/dev-debug` moves a `reported` bug to `debugging`; it also resumes a bug already `debugging`, and refuses any other status.
- [ ] F-0023-4: `/dev-debug` writes the divergence and its cause into the bug ticket's Findings section.
- [ ] F-0023-5: `/dev-debug` creates the fix ticket (a feature ticket for a user-visible divergence, a technical ticket for a non-functional one), linked to the bug through `related_to` on both tickets.
- [ ] F-0023-6: `/dev-debug` sets the bug to `understood` once Findings is written and the fix ticket exists.
- [ ] F-0023-7: `/dev-implement` never picks a bug ticket.
- [ ] F-0023-8: `/pm-status` lists `reported` bugs in a section of their own, in the PDR-0004 order, and lists `debugging` bugs under In progress.
- [ ] F-0023-9: `/pm-deprecate` can deprecate a bug ticket at any status.
- [ ] F-0023-10: `/pm-lint` accepts the `B` prefix and the bug statuses, and doesn't report a bug ticket's missing Problem section or acceptance criteria as errors.
- [ ] F-0023-11: `README.md` lists `/dev-debug` among the development skills, and updates the entries of the existing skills whose behaviour changes: `/pm-capture` (bug type), `/pm-status` (`reported` bugs section, `debugging` bugs under In progress), `/pm-deprecate` (bugs at any status), `/pm-lint` (`B` prefix, bug statuses, no Problem or acceptance criteria on bugs) and `/dev-implement` (never picks bugs).
- [ ] F-0023-12: `README.md` documents the bug ticket: the `bug` type and its fix ticket linked through `related_to` (Types), its sections and statuses (`reported` → `debugging` → `understood`, plus `deprecated`) (Lifecycle), those states and the skills that move between them (`/pm-capture`, `/dev-debug`, `/pm-deprecate`) in the lifecycle diagram, and the new type and statuses in Frontmatter possible values.

## Open questions

<!-- what keeps this ticket at "clarifying" -->

## Notes / history
