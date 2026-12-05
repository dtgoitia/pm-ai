---
name: dev-design
description: Design the implementation of a product ticket — the target state and a deterministic check for each acceptance criterion, with minimal drift from the existing code and architecture — in its implementation ticket's Proposed implementation, then hand over to /dev-task-up. A step of the implementation loop driven by /dev-implement; runs only on an implementation ticket at `designing_implementation`. Use when the loop reaches design, or the user runs /dev-design <product ticket ID>.
---

# dev-design

The "design implementation" step of the implementation loop (PDR-0006). It specifies an implementation that satisfies the product ticket's acceptance criteria with minimal drift from the existing implementation and architecture, in the **Proposed implementation** section of `product/implementations/<product ticket ID>.md`. Run the bundled script (path relative to this skill's base directory) from the project root, or from the implementation's worktree; pass `--product-dir <path>` if the product directory isn't `./product`.

The argument is the product ticket's ID (e.g. `F-0013`).

## Steps

1. **Check.**

   ```bash
   python3 <skill-base-dir>/scripts/design.py check <ID>
   ```

   It prints JSON: the product ticket's path and acceptance `criteria` (ID and text), the current `proposed_implementation`, whether this is a `loop_back` from product verification, and the `product_verification_notes`. If it refuses (the ticket isn't at `designing_implementation`, or there's no implementation ticket), say so and stop: this skill only runs as that step of the loop.

2. **Read.** The product ticket (problem, proposed behaviour, acceptance criteria), its related tickets and decisions (PDRs and ADRs), and the code the change touches. On a loop-back, the **Product verification notes** list the criteria that weren't met and why: the revised design must fix them.

3. **Is the product ticket clear?** If you can't design it without guessing what the product should do (a contradiction, a missing rule, an acceptance criterion that can't be told met or not), don't guess:

   ```bash
   python3 <skill-base-dir>/scripts/design.py unclear <ID> <<'QUESTIONS'
   <what's unclear, as a question>
   QUESTIONS
   ```

   It adds the questions to the product ticket's **Open questions**, moves it from `in_progress` back to `clarifying`, and deletes the implementation ticket. Stop the loop there and tell the user: the ticket goes back through `/pm-refine`, and `/dev-implement` starts a new loop once it's ready again. Design choices (how to build it) are never a reason to stop: make them yourself.

4. **Design.** Make the design choices yourself, without asking the user; follow the existing ADRs.
   - **Target state, not steps:** describe what the code looks like once the ticket is implemented (modules, files, interfaces, data, behaviour), changing the existing implementation and architecture as little as possible. No tasks or checklists: breaking it down is `/dev-task-up`'s job.
   - **Checks:** end with a `### Checks` subsection. Cover every acceptance criterion with at least one check — a command that exits 0 when the criterion is met, naming its ID. When the project has a test suite, the command runs tests added to it, so they keep guarding against regressions; say how a test refers to the criterion ID (its name, a comment, a marker...). Mark a criterion that can't be checked deterministically, with why:

     ```markdown
     ### Checks

     - F-0013-2: `pytest tests/dev_design -k refuses`
     - F-0013-5: not deterministically checkable: it's about how the skill behaves with the user
     ```

   - **ADRs only for big architectural changes** (a new dependency, storage, a new module boundary...), written the way `/pm-complete` writes decisions. Smaller choices live in the Proposed implementation.
   - **Loop-back:** revise the Proposed implementation in place, so it describes the new target state (git keeps the earlier version). Never change either verification notes section.

5. **Write it.**

   ```bash
   python3 <skill-base-dir>/scripts/design.py write <ID> <<'DESIGN'
   <the whole Proposed implementation, ending with ### Checks>
   DESIGN
   ```

   It replaces the Proposed implementation and nothing else, and refuses a design that leaves a criterion uncovered, names a criterion the product ticket doesn't have, or contains tasks: fix what it lists and write again.

6. **Hand over.**

   ```bash
   python3 <skill-base-dir>/scripts/design.py finish <ID>
   ```

   It moves the implementation ticket `designing_implementation` → `implementation_designed` → `tasking_up`. Then start `/dev-task-up <ID>`.

7. **Report** the design in a few lines (what changes, which ADRs were written) and the new status, or the questions that sent the product ticket back to `clarifying`.
