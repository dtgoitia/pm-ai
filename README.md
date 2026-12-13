# `pm-ai`

Framework to manage product-management specifications - _spec_ as in spec-driven developments.

This repository is aimed to be installed as user-level agent-skills, and be compatible with Claude Code and Codex.

## Skills

- [`pm-init`](./skills/pm-init/): scaffolds product-related directories in an existing repository
- [`pm-status`](./skills/pm-status/): shows the user what is ready to be picked up, in progress, blocked, waiting to be debugged and still needs refinement
  - lists ready tickets in the order `/dev-implement` picks them, and blocked tickets with their open blockers
  - a "To debug" section lists the `reported` bugs in the same order, so the first one is the next to investigate with `/dev-debug`; `debugging` bugs are listed under "In progress"
  - groups tickets by their `status` as written and never changes files: stale statuses are `/pm-lint`'s concern
  - a "Needs refinement" section lists the `idea` and `clarifying` tickets in the same order, so the first one is the one whose refinement gets the most work ready; when nothing is ready or in progress, it suggests refining that one
  - a "PM runs" section lists the worktrees PM skill runs left open (running in another session, or interrupted), with their ticket, skill and path
- [`pm-capture`](./skills/pm-capture/): guides the user to capture a new product ticket
  - captures a bug as a `B-nnnn` ticket at `reported`, from its own template (`templates/bug.md`); every other type starts at `idea`
  - writes in its own worktree and branch (`scripts/pm_run.py`), never in the main working tree, and squashes its changes into one commit on the main branch when it ends, finished or stopped partway; an interrupted run is resumed by running the skill again on the same ticket; a new ticket whose ID was taken on the main branch meanwhile gets the next free one when it merges
- [`pm-refine`](./skills/pm-refine/): guides the user to clarify and refine a new product ticket requirements
  - without a ticket ID, lists the tickets that need refinement in `/pm-status`'s order and suggests the first one
  - moves the ticket from `idea` to `clarifying`, then to `ready` (or `ready_but_blocked`) once the user approves it
  - a ticket is ready when its problem and proposed behaviour are filled in, it lists acceptance criteria, and it has no open questions
  - adds and removes relationships between tickets on both sides at once (`scripts/relate.py`), refusing cycles
  - writes in its own worktree and branch (`scripts/pm_run.py`), never in the main working tree, and squashes its changes into one commit on the main branch when it ends, finished or stopped partway; an interrupted run is resumed by running the skill again on the same ticket
- [`pm-complete`](./skills/pm-complete/): marks a product ticket as done, unblocks dependents
  - for a question, records its outcome as a decision:
    - PDR: `product/decisions/pdrs/`
    - ADR: `product/decisions/adrs/`
  - writes in its own worktree and branch (`scripts/pm_run.py`), never in the main working tree, and squashes its changes into one commit on the main branch when it ends, finished or stopped partway; an interrupted run is resumed by running the skill again on the same ticket; run by `/dev-implement`, it works in the implementation's worktree instead
- [`pm-deprecate`](./skills/pm-deprecate/): marks a product ticket as deprecated, and potentially superseded by another feature
  - helps user to capture the rationale behind the deprecation of a previously implemented idea, in a `## Deprecation` section
  - links the replacement (an existing ticket, or a new one captured on the spot) with `supersedes` / `superseded_by`
  - reviews each ticket it was blocking: move the link to the replacement, drop it, or deprecate that ticket too
  - deprecates a bug at any of its statuses (`reported`, `debugging`, `understood`)
  - writes in its own worktree and branch (`scripts/pm_run.py`), never in the main working tree, and squashes its changes into one commit on the main branch when it ends, finished or stopped partway; an interrupted run is resumed by running the skill again on the same ticket
- [`pm-lint`](./skills/pm-lint/): checks integrity of product-related files:
  - ensure in-file titles are aligned with the file names (tickets and decisions)
  - detect tickets or decisions with the same ID
  - detect cyclic dependencies
  - detect contradictory dependencies
  - check questions and their decision records point at each other
  - check implementation tickets: product ticket, file name, status and failure counts
  - check acceptance criterion IDs: missing, duplicated, or with another ticket's prefix
  - switch tickets between `ready` and `ready_but_blocked` as their blockers change
  - accepts bug tickets: `B` IDs and the bug statuses (`reported`, `debugging`, `understood`); a bug has no Problem section or acceptance criteria, and neither is reported
  - checks from the main working tree; the fixes it writes go in its own worktree and branch (`scripts/pm_run.py`), squashed into one commit on the main branch at the end
- [`pm-semantic-lint`](./skills/pm-semantic-lint/): heavy duty check that finds contradictory tickets by inspecting their body
  - reads the vision, every ticket (whatever its status) and every decision; token-heavy, unlike the local `pm-lint` scripts
  - finds contradictions, duplicates, missing relationships and stale references, quoting the evidence
  - reports everything first, then fixes findings one by one once the user confirms
  - the fixes it writes go in its own worktree and branch (`scripts/pm_run.py`), squashed into one commit on the main branch at the end

Development skills (`dev-`), which implement product tickets through the [implementation loop](#implementation-ticket-lifecycle), and investigate bugs:

- [`dev-debug`](./skills/dev-debug/): investigates a bug ticket (`/dev-debug <ID>`); it isn't a step of the implementation loop
  - moves a `reported` bug to `debugging` (or resumes a `debugging` one), and refuses any other status
  - finds why the behaviour diverges from what's expected, without fixing the code, and writes the divergence and its cause in the bug's Findings
  - creates the fix ticket with the user: a feature ticket for a user-visible divergence, a technical ticket for a non-functional one, linked to the bug through `related_to` on both tickets
  - ends the bug at `understood`, its final status: the fix ticket goes through `/pm-refine` and `/dev-implement`, and the bug stays as a record for later analysis
  - writes in its own worktree and branch (`scripts/pm_run.py`), never in the main working tree, and squashes its changes into one commit on the main branch when it ends, finished or stopped partway; an interrupted run is resumed by running the skill again on the same ticket
- [`dev-implement`](./skills/dev-implement/): the orchestrating skill: implements the next ready ticket, or resumes one (`/dev-implement <ID>`)
  - picks the ready feature or technical ticket that unblocks the most open work, then the oldest (questions are answered by people, and bugs are investigated with `/dev-debug`: it never picks either), and claims it by moving it to `in_progress`, so concurrent agents never pick the same ticket
  - gives it its own worktree, branch and implementation ticket, then runs the steps below one after another; it never implements the ticket itself
  - decides the next step after each verification: "No errors found" moves on; errors loop back to task up (implementation) or design (product); a verification failing 3 times in a row stops the loop for the user
  - once both verifications pass, completes the ticket with `/pm-complete` (without asking again) and squashes the work into one commit on the main branch
  - `/dev-implement <ID>` resumes a stopped loop and resets the failure counts; without an ID it never resumes one

The steps it runs:

- [`dev-design`](./skills/dev-design/): specifies the implementation that satisfies a product ticket's acceptance criteria, with minimal drift from the existing code and architecture
  - runs only on an implementation ticket at `designing_implementation`, and moves it to `tasking_up` once the design is written
  - writes the Proposed implementation: the target state and a check for every acceptance criterion (or why it can't be checked), never tasks
  - makes design choices itself, and writes ADRs only for big architectural changes
  - on a loop-back, revises the design from the product verification notes
  - sends an unclear product ticket back to `clarifying` with its open questions, and deletes the implementation ticket
- [`dev-task-up`](./skills/dev-task-up/): breaks an implementation ticket's Proposed implementation into a numbered checklist of small tasks
  - runs only on an implementation ticket at `tasking_up`, and moves it to `coding` once tasks are written
  - each task leaves the project working and carries its own tests
  - on a loop-back, appends fix tasks for the implementation verification errors, continuing the numbering
- [`dev-code`](./skills/dev-code/): carries out an implementation ticket's tasks in order, tests first
  - runs only on an implementation ticket at `coding`, and moves it to `verifying_implementation` once every task is checked
  - for each task, commits its failing tests, then the code that makes them pass, both tagged with the task ID (`<product ticket ID>-T<n>`)
  - stops and asks the user when a task can't be done
- [`dev-verify-implementation`](./skills/dev-verify-implementation/): checks that the code matches the implementation ticket's Proposed implementation
  - runs only on an implementation ticket at `verifying_implementation`, and stops at `implementation_verified`
  - runs every check, and compares the branch's changes with the design: missing or different parts, missing or failing checks, and drift
  - records one item per misalignment in the implementation verification notes, or "No errors found"
- [`dev-verify-product`](./skills/dev-verify-product/): checks that the implementation satisfies the product ticket's acceptance criteria
  - runs only on an implementation ticket at `verifying_product`, and stops at `product_verified`
  - runs every check and trusts the passing ones; judges the criteria marked as not deterministically checkable; reports criteria neither checked nor marked
  - records one item per unmet criterion in the product verification notes, or "No errors found", followed by the criteria it judged

## Ticket

Represents a product-related unit.

### Types

- feature: a capability a user sees
  - examples: "export reports as CSV", "support dark mode", etc.

- technical: a "non-functional" requirement
  - examples: "add rate limits to the API", "migrate DB to Postgres 17", etc.

- question: an open issue that must be resolved to unblock work
  - examples: "should support multi-tenant accounts?", "should exports be sync or async?", etc.
  - output: it produces a feature decision (PDR, Product Decision Record) or an technical decision (ADR, Architecture Decision Record)

- bug: behaviour that diverges from what's expected (PDR-0013)
  - examples: "saving crashes on an empty file", "export drops the last row", etc.
  - output: it isn't implemented: `/dev-debug` writes the divergence and its cause in the bug's Findings, and creates the feature or technical ticket that fixes it, linked to the bug through `related_to`; the bug stays as a record of the divergence, so bugs can later be analysed together for patterns (e.g. a kind of bug that comes from this framework itself)

### Acceptance criteria

The `## Acceptance criteria` section of a ticket is a checklist. In feature and technical tickets, each criterion has an ID: the ticket's ID and a number, right after the checkbox:

```markdown
- [ ] F-0012-1: `README.md` documents the implementation ticket format
- [x] F-0012-2: A template for the implementation ticket exists
```

IDs are stable, so the checks of an implementation ticket can point at them: deleting or reordering criteria doesn't change the others' IDs, and a new criterion takes the highest number in the ticket + 1. `/pm-refine` and `/pm-capture` number new criteria with `scripts/number_criteria.py`, and `/pm-lint` flags criteria without an ID in tickets that are `ready` or beyond (not `idea` or `clarifying`), IDs used twice in a ticket, and IDs with another ticket's prefix. Question tickets' criteria aren't numbered.

### Lifecycle

Feature, technical and question tickets go through these statuses; bugs have [their own](#bug-ticket-lifecycle).

1. `idea`: a vaguely captured thought or intent
2. `clarifying`: a unit still in the process of being explored
3. either:
   - `ready`: a unit ready to be implemented
   - `ready_but_blocked`: a unit that would be ready, but at least one of its blockers is neither `done` nor `deprecated`
4. `in_progress`: a unit in the process of being built -- see [implementation ticket lifecycle](#implementation-ticket-lifecycle)
5. `done`: a deployed unit
6. `deprecated`: the unit is no longer deployed

`ready` and `ready_but_blocked` are derived from the blockers, so skills never pick between them by hand: they set either one and run `scripts/sync_ready_status.py`, which sets the right one deterministically. A blocker counts whether it is declared on the blocked ticket (`blocked_by`) or on the blocker (`blocks`).

#### Bug ticket lifecycle

A bug ticket (`B-nnnn`) has these sections: Steps to reproduce, Expected vs. actual behaviour, Findings, Open questions and Notes / history. It has no Problem, Proposed behaviour or Acceptance criteria section: Expected vs. actual already says what is wrong, and a bug is never implemented.

1. `reported`: the bug is reported/captured (`/pm-capture`)
2. `debugging`: the bug is being investigated (`/dev-debug`)
3. `understood`: the bug's cause is understood and documented in its Findings, and the fix ticket exists (`/dev-debug`); its final status, even if the fix isn't built yet, so it counts as closed like `done`
4. `deprecated`: from any status (`/pm-deprecate`), e.g. a bug that can't be reproduced

```mermaid
stateDiagram-v2
  [*]        --> reported   : <code>/pm-capture</code>
  reported   --> debugging  : <code>/dev-debug</code>
  debugging  --> understood : <code>/dev-debug</code><br>findings written, fix ticket created
  reported   --> deprecated : <code>/pm-deprecate</code>
  debugging  --> deprecated : <code>/pm-deprecate</code>
  understood --> deprecated : <code>/pm-deprecate</code>
```

#### Implementation ticket lifecycle

1. `designing_implementation`: the desired implementation to satisfy the acceptance of the product ticket is not clear yet, working on it
2. `implementation_designed`: the desired implementation is clear and ready to be tasked_up
3. `tasking_up`: started preparing the tasks to transition from the current implementation to the chosen implementation
4. `tasked_up`: the tasks to transition from the current implementation to the chosen implementation are ready
5. `coding`: started executing tasks
6. `coded`: all tasks are completed
7. `verifying_implementation`: started checking that the current implementation matches the chosen implementation
8. `implementation_verified`: finished checking that the current implementation matches the chosen implementation, whatever the outcome; the outcome (errors found, or "No errors found") is in the implementation verification notes
9. `verifying_product`: started checking that the current implementation satisfies the acceptance criteria of the product ticket
10. `product_verified`: finished checking that the current implementation satisfies the acceptance criteria of the product ticket, whatever the outcome; the outcome (errors found, or "No errors found") is in the product verification notes

```mermaid
stateDiagram-v2
  state "product ticket" as product {
    [*]               --> idea              : <code>/pm-capture</code>
    idea              --> clarifying        : <code>/pm-refine</code>
    clarifying        --> ready             : <code>/pm-refine</code>
    clarifying        --> ready_but_blocked : <code>/pm-refine</code>
    ready_but_blocked --> ready
    ready             --> designing_implementation : <code>/dev-implement</code>
    designing_implementation --> clarifying : <code>/dev-design</code><br>unclear product ticket
    product_verified  --> done              : <code>/pm-complete</code><br>called by <code>/dev-implement</code>
    done              --> deprecated        : <code>/pm-deprecate</code>
  }

  state "implementation ticket" as in_progress {
    implementation_verified --> verifying_product       : <code>/dev-implement</code><br>no errors
    implementation_verified --> tasking_up              : <code>/dev-implement</code><br>implementation errors
    product_verified        --> designing_implementation : <code>/dev-implement</code><br>product errors

    state "/dev-design" as design {
      designing_implementation --> implementation_designed
      implementation_designed  --> tasking_up
    }

    state "/dev-task-up" as task {
      tasking_up --> tasked_up
      tasked_up  --> coding
    }

    state "/dev-code" as code {
      coding --> coded
      coded  --> verifying_implementation
    }

    state "/dev-verify-implementation" as verify_impl {
      verifying_implementation --> implementation_verified
    }

    state "/dev-verify-product" as verify_product {
      verifying_product --> product_verified
    }
  }
```

#### Implementation ticket format

One implementation ticket per product ticket being implemented, at `product/implementations/<product ticket ID>.md` (e.g. `product/implementations/F-0012.md`). It has no ID of its own, and it is ephemeral: deleted once the product ticket is implemented. Workflow skills create it from [`templates/implementation.md`](./templates/implementation.md), titled `# Implementation of <product ticket ID>`.

Frontmatter:

- `product_ticket`: the ID of the product ticket it implements, matching the file name
- `status`: one of the ten statuses of the [implementation ticket lifecycle](#implementation-ticket-lifecycle); `verifying_*` means a verification has started, `*_verified` that it is complete, whatever its outcome
- `implementation_verification_failures` / `product_verification_failures`: how many times in a row each verification has failed, starting at 0

Sections:

- **Proposed implementation:** the target state, plus the deterministic checks in a `### Checks` subsection. Each check is a command that passes when it exits 0 and names the acceptance criterion ID it covers. Every criterion is covered by at least one check, or is marked as not deterministically checkable:

  ```markdown
  ### Checks

  - F-0013-2: `pytest tests/dev_design -k refuses`
  - F-0013-5: not deterministically checkable: it's about how the skill behaves with the user
  ```

- **Tasks:** a numbered checklist (`- [ ] 1. …`). Numbers are never reused.
- **Implementation verification notes** / **Product verification notes:** the errors found, or "No errors found". Empty means no outcome has been recorded yet.

`/pm-lint` flags an implementation ticket whose `product_ticket` is missing, doesn't match its file name or doesn't exist, whose `status` isn't one of the ten values, or whose failure counts aren't non-negative integers.

#### Worktrees and branches

Each implementation attempt runs in its own git worktree, on its own development branch, so several agents can work in the repository at once and every failed verification leaves a trail to inspect (PDR-0012). `/dev-implement` does the git work with `scripts/worktree.py`:

- **Claim:** the product ticket's `in_progress` status is committed on the main branch before the worktree is created, so agents in other worktrees see it.
- **Location and naming:** the worktree is `.worktrees/<product ticket ID>-<n>/` on a new branch `dev/<product ticket ID>-<n>`, where `<n>` is the attempt number, starting at 1: a later attempt never collides with a kept one. `.worktrees/` is listed in `.git/info/exclude`, so ignoring it needs no commit.
- **Commit trail:** the implementation ticket is created in the worktree, and every implementation ticket status change is committed on the development branch, together with what the step just wrote (on any `dev/` branch, the status change commits everything); `/dev-code` adds a commit for each task's tests and one for its code.
- **Finishing:** when both verifications pass, the main branch is merged into the development branch and every check runs again. The branch then reaches the main branch as a single squashed commit, which marks the product ticket done and deletes the implementation ticket, and the worktree and branch are removed.
- **Kept for inspection:** on a merge conflict, a check failing after the main branch was merged, or any other stop for the user, the worktree and branch are kept. When `/dev-design` sends the product ticket back to `clarifying`, that change is committed on the main branch, and the worktree and branch are kept too; the next attempt uses `<n>+1`.
- **Cleanup** of kept worktrees and branches is left to the user (`git worktree remove`, `git branch -D`).

### Frontmatter possible values

- `type`: feature | technical | question | bug
- `status`: idea | clarifying | ready | ready_but_blocked | in_progress | done | deprecated; bugs only: reported | debugging | understood (and deprecated)
- `related_to`: IDs of other tickets
- `blocks`: IDs of other tickets
- `blocked_by`: IDs of other tickets
- `supersedes`: IDs of other tickets
- `superseded_by`: IDs of other tickets
- `created_at`: when the ticket was captured (set by `/pm-capture`)
- `completed_at`: when the ticket was marked as done (set by `/pm-complete`)
- `decision`: questions only, the ID of the decision that answered it (set by `/pm-complete`)
- `deprecated_at`: when the ticket was deprecated (set by `/pm-deprecate`)

## Decision

The outcome of a `question` ticket, created by `/pm-complete`:

- `product/decisions/pdrs/PDR-nnnn-<slug>.md`: a Product Decision Record, for decisions that change what users see or can do
- `product/decisions/adrs/ADR-nnnn-<slug>.md`: an Architecture Decision Record, for decisions that change how the system is built

PDRs and ADRs are numbered independently. A decision's `question` field and the question's `decision` field point at each other.

## Installation

The skills are installed at user level (available in every project) by symlinking each `skills/<name>/` folder into the agents' user skill directories:

| Agent       | User skills directory |
|-------------|-----------------------|
| Claude Code | `~/.claude/skills/`   |
| Codex       | `~/.agents/skills/`   |

Because they are symlinks, the installed skills always run the code checked out in this repository: edit, `git pull` or switch branches here and every project picks up the change immediately. The skills also rely on the shared `scripts/` directory at the repository root, which they find by following the symlink back here — so keep the clone in place after installing.

### Install

```bash
git clone <repo-url> ~/projects/pm-ai
~/projects/pm-ai/install.sh
```

Repeat on each device. Re-run `install.sh` after adding or removing a skill: it links new skills, removes links to skills that no longer exist, and leaves correct links alone. It never overwrites anything that isn't a symlink into this repository; such conflicts are reported and make the script exit with status 1.

To install into other directories, set `CLAUDE_SKILLS_DIR` and/or `CODEX_SKILLS_DIR`:

```bash
CODEX_SKILLS_DIR=/somewhere/else ./install.sh
```

### pm-lint hook

`install.sh` also registers a hook that runs `/pm-lint`'s checks whenever a turn changes product frontmatter:

| Agent       | Hooks file                | Override with     |
|-------------|---------------------------|-------------------|
| Claude Code | `~/.claude/settings.json` | `CLAUDE_SETTINGS` |
| Codex       | `~/.codex/hooks.json`     | `CODEX_HOOKS`     |

Only the hook's own entries are added or removed; every other setting and hook in those files is kept. Codex runs a new or changed hook only once you trust it: run `/hooks` in Codex after installing (and again after an update changes the hook).

How it behaves:

1. When you submit a prompt (`UserPromptSubmit`), it fingerprints the frontmatter of every file in `product/tickets/`, `product/decisions/` and `product/implementations/`. Projects without a `product/tickets/` directory are ignored.
2. When the agent stops (`Stop`), it checks whether any frontmatter changed during the turn (edited, created or deleted files; body-only edits don't count). If so, it runs the same checks as `/pm-lint` (duplicate IDs, file names, relationships, decisions, implementation tickets, acceptance criterion IDs, ready statuses), without changing anything.
3. If the checks find problems, the agent isn't allowed to stop: it gets the report and runs `/pm-lint`, which asks you before fixing anything. If problems remain after that, you only get a warning, so the hook can't loop.

Snapshots are kept in `${XDG_STATE_HOME:-~/.local/state}/pm-ai/hooks/` and cleaned up after 7 days.

### Update

```bash
git -C ~/projects/pm-ai pull
```

### Uninstall

```bash
~/projects/pm-ai/install.sh --uninstall
```

This removes only the symlinks that point into this repository, and the pm-lint hook entries from the agents' hooks files.

## Development

### Prerequisites

- [Nix](https://nixos.org/download/) with flakes enabled: provides every tool needed (Python 3.14 with pytest, `uv`, `markdownlint`) and the git hooks
- [direnv](https://direnv.net/) with [nix-direnv](https://github.com/nix-community/nix-direnv) (optional): loads the development shell automatically when you `cd` into the repository

### Set up

```bash
git clone <repo-url> ~/projects/pm-ai
cd ~/projects/pm-ai
```

Then enter the development shell, either automatically with direnv:

```bash
echo 'use flake' > .envrc   # only if the clone has no .envrc yet
direnv allow
```

or manually, in each new terminal:

```bash
nix develop
```

The first time takes a while, as Nix builds the shell; later loads are cached. Entering the shell also installs the git pre-commit hook.

To try your changes from other projects, install the skills from this clone (see [Installation](#installation)). They are symlinks, so every edit is live immediately.

### Repository layout

| Path                       | Contents                                                                                                                                                                             |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `skills/<name>/SKILL.md`   | The skill's instructions, as read by the agent                                                                                                                                       |
| `skills/<name>/scripts/`   | Python scripts the skill runs                                                                                                                                                        |
| `skills/<name>/templates/` | Files the skill copies into a project (`vision.md`, `ticket.md`, `decision.md`, ...)                                                                                                   |
| `templates/`               | Files shared by several skills: the implementation ticket template (`implementation.md`)                                                                                            |
| `scripts/`                 | Code shared by every skill: frontmatter parsing and editing (`pm_tickets.py`), implementation tickets (`pm_implementations.py`), worktrees and branches (`worktree.py`), slugs (`pm_common.py`), the blocking graph and `/dev-implement` order (`pm_graph.py`), acceptance criteria (`pm_criteria.py`, `number_criteria.py`), `sync_ready_status.py` |
| `tests/<name>/`            | Tests for a skill's scripts (`tests/pm_lint/`, ...); `tests/scripts/` tests the shared code                                                                                          |
| `tests/conftest.py`        | Fixtures shared by all tests: a temporary `product/` directory, `write_ticket`, `write_decision`, ...                                                                                  |
| `hooks/`                   | The pm-lint agent hook (`pm_lint_hook.py`) and the script that registers it in the agents' settings (`register_hooks.py`)                                                            |
| `install.sh`               | Installs the skills by symlinking them, and registers the hook (see [Installation](#installation))                                                                                   |

Skill scripts import the shared code by adding the repository's `scripts/` directory to `sys.path`, found from their own real location (`Path(__file__).resolve().parents[3] / "scripts"`), which is why installed skills must stay symlinked to this clone.

`SKILL.md` files never point outside their own skill directory (no `<skill-base-dir>/../../scripts/...`): agents may normalize such a path as text, which skips the symlink and lands in `~/.claude/`. A skill that needs a shared script gets a small wrapper in its own `scripts/` that runs it (`pm-refine/scripts/relate.py`, `pm-lint/scripts/sync_ready_status.py`, ...). `tests/test_installed_skill_paths.py` enforces this.

### Conventions

- **Deterministic work goes in scripts.** Anything that must always give the same result (IDs, file names, frontmatter edits, status changes) is a Python script the skill runs; `SKILL.md` keeps the steps that need judgment or the user's input.
- **Scripts use only the standard library**, so they run with any `python3` in any project, without installing anything.
- **Tests first.** Write the tests for new script logic, check that they fail for the right reason, then implement until they pass.

### Checks

Run the tests from the development shell:

```bash
pytest
```

The pre-commit hook runs on every commit:

- `markdownlint` on Markdown files (line length is not checked)
- `pytest`, when a Python file changed

To run the same checks as CI would, in a clean sandbox:

```bash
nix flake check
```

The sandbox only sees files tracked by git, so `git add` new files first, or they will be missing from the check.
