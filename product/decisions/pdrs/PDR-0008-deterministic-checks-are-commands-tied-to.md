---
id: PDR-0008
title: Deterministic checks are commands tied to acceptance criteria
question: Q-0015
created_at: 2026-11-29T20:09:35+01:00
---

## Context

The Proposed implementation of an implementation ticket includes deterministic checks that verify the product ticket's acceptance criteria (PDR-0006), and both verification skills rely on them. The skills run inside arbitrary projects, whose toolchain and test setup pm-ai doesn't know, and the implementation ticket is deleted once the product ticket is implemented.

## Decision

- **Form:** each check is a **command** written in the Proposed implementation. It passes when it exits 0, and fails when it exits 1, the failing-tests exit code of pytest and most test runners; any other exit code means the tests didn't run (e.g. an import error), so they don't count as failing when "Code" writes them first. When the project has a test suite, the command should run tests added to it, so the checks outlive the ephemeral implementation ticket and keep guarding against regressions.
- **Mapping:** every acceptance criterion of the product ticket is covered by at least one check, and each check names the criterion it covers, so a failure points at the unmet criterion.
  - Every acceptance criterion of a feature or technical ticket has an ID: the ticket's ID and an incremental integer, joined by a hyphen (e.g. `F-0012-1`).
  - Acceptance criteria IDs are stable: deleting or reordering criteria doesn't change the other IDs. A new criterion takes the highest number in the ticket + 1, so a number is reused only if the highest-numbered criterion was deleted (F-0021).
  - Each check refers to the criterion it covers by this ID.
- **Criteria that can't be checked deterministically:** the Proposed implementation marks them explicitly. "Verify product" judges them itself, without asking the user to confirm, and says so in its notes.
- **Responsibilities:**
  - "Design implementation" specifies the checks.
  - "Code" writes them, tests first.
  - "Verify implementation" confirms they exist as specified, runs them, and makes sure they pass.
  - "Verify product" runs them.

## Consequences

- A command works in any project, whatever its toolchain, while still letting projects with a test suite keep the checks as regression tests.
- "Verify product" can report which acceptance criteria fail, and which ones were judged rather than checked (F-0017).
- "Verify implementation" treats a missing or different check, or a failing one, as a misalignment with the Proposed implementation (F-0016).
- The skills in F-0013 and F-0015 follow these responsibilities.
- How a test refers to a criterion's ID (test name, comment, marker...) is left to each project and to "design implementation", since pm-ai can't assume a test framework.
- In a project without a test suite, the checks live only in the implementation ticket and are deleted with it, so they verify the change once but don't guard against regressions.

## Notes / history

- 2026-11-29: decided with the user while refining Q-0015.
- 2026-11-29: amended the stable-ID rule while refining F-0021: "a number is never reused" became "a new criterion takes the highest number in the ticket + 1", so the highest-numbered criterion's number can be reused after it is deleted.
- 2026-12-05: amended while refining F-0016: "verify implementation" also runs the checks and makes sure they pass.
- 2026-12-05: amended with the user: the implement step became the code step (PDR-0011).
- 2026-12-06: amended: a failing check exits 1; any other non-zero exit code means the tests didn't run, after F-0020's tests failed on an import error and were taken as failing.
