---
name: pm-lint
description: Check product ticket and decision files for corruption — duplicate IDs, file names whose slug no longer matches the ticket title, circular or out-of-sync relationships (blocks/blocked_by, supersedes/superseded_by), questions and decision records (PDR/ADR) that don't point at each other, acceptance criteria without a valid ID, malformed implementation tickets, stale `ready` / `ready_but_blocked` statuses — and help fix them. Use when the user runs /pm-lint or asks to check, validate, or clean up the product/ tickets.
---

# pm-lint

Detects inconsistencies in `product/tickets/`, in the decision records (PDRs in `product/decisions/pdrs/`, ADRs in `product/decisions/adrs/`) and in the implementation tickets (`product/implementations/`). Bug tickets (`B-nnnn`, statuses `reported`, `debugging`, `understood`) are checked like any other ticket; they have no Problem section and no acceptance criteria, and neither is reported. Run the bundled scripts (paths relative to this skill's base directory) from the project root; pass `--product-dir <path>` if the product directory isn't `./product`.

Checks only read the files, so they run from the project root. **Fixes go in a PM run** (F-0025): before you apply the first fix that writes a file, open one:

```bash
python3 <skill-base-dir>/scripts/pm_run.py open lint
```

It prints JSON with the `worktree` the fixes are written in: `cd` there, and run every later check and fix from it, never in the project root. `"nested": true` means you're already in an isolated worktree (an implementation worktree, or another skill's run): keep working there, and don't close the run at the end. A lint that fixes nothing opens no run.

## Steps

1. **Duplicate IDs.**

   ```bash
   python3 <skill-base-dir>/scripts/check_duplicates.py
   ```

   Lists on stderr every ticket or decision ID used by more than one file (exit code 1 if any). For each duplicate, show the user the files involved and help them decide which ticket keeps the ID. The other one gets a new ID, updated in both its frontmatter and file name, and in every reference that meant it:
   - ticket: new ID from `/pm-capture`'s `next_id.py`; references in `related_to` / `blocks` / `blocked_by` / `supersedes` / `superseded_by`, and in the `question` field of its decision
   - decision: new ID from `/pm-complete`'s `next_decision_id.py`; reference in its question's `decision` field Don't change IDs without the user's confirmation.

2. **File names vs. titles.** For tickets and decisions alike, the frontmatter `title` is the source of truth; the file name must be `<id>-<slug>.md`.

   ```bash
   python3 <skill-base-dir>/scripts/sync_slugs.py --dry-run
   ```

   Show the user the planned renames, then apply them by running the script without `--dry-run`. Report any skipped files (stderr) with their reason — a file-name ID that differs from the frontmatter ID needs the user to decide which one is correct.

3. **Relationships.**

   ```bash
   python3 <skill-base-dir>/scripts/check_relations.py
   ```

   Lists on stderr (exit code 1 if any):
   - **self-references** — a ticket listing itself in any relationship field
   - **unknown IDs** — references to tickets that don't exist
   - **out-of-sync pairs** — `A blocked_by B` without `B blocks A` (or the reverse), and likewise for `supersedes` / `superseded_by`
   - **cycles** — in the blocking graph (`A blocks B blocks … blocks A`) and in the supersession graph (`A supersedes B supersedes … supersedes A`)

   `related_to` has no direction, so it can't form a meaningful cycle; it is only checked for self-references and unknown IDs.

   Don't fix these automatically — each needs a decision only the user can make. For each problem, show the tickets involved (titles included) and propose a fix, then edit the frontmatter once the user confirms:
   - out of sync: either add the missing inverse entry, or remove the stale one if the relationship no longer holds
   - cycle: ask which link in the cycle is wrong and remove it from both sides of the pair
   - self-reference / unknown ID: remove the entry, or correct it if it's a typo for an existing ID

4. **Decisions.**

   ```bash
   python3 <skill-base-dir>/scripts/check_decisions.py
   ```

   A decision answers one question: its `question` field names the question, and the question's `decision` field names it back. Lists on stderr (exit code 1 if any):
   - **misplaced** — a PDR outside `product/decisions/pdrs/`, or an ADR outside `product/decisions/adrs/`
   - **missing question** — a decision without a `question` field
   - **unknown ID** — a `question` or `decision` field naming something that doesn't exist
   - **not a question** — a decision answering a feature or technical ticket, or such a ticket having a `decision` field
   - **out of sync** — one side of the link doesn't point back, or points elsewhere
   - **missing decision** — a `done` question without a `decision`

   Don't fix these automatically. A misplaced decision is moved to its kind's directory (`git mv` when the project uses git) once the user confirms. For the rest, show the files involved (titles included), propose a fix and edit the frontmatter once the user confirms. For a missing decision, offer to write one the way `/pm-complete` does (step 3 of its instructions).

5. **Implementation tickets.**

   ```bash
   python3 <skill-base-dir>/scripts/check_implementations.py
   ```

   An implementation ticket is named after the product ticket it implements (`product/implementations/<product ticket ID>.md`). Lists on stderr (exit code 1 if any):
   - **missing product ticket** — no `product_ticket` field
   - **name mismatch** — `product_ticket` doesn't match the file name
   - **unknown ID** — `product_ticket` names a ticket that doesn't exist
   - **invalid status** — `status` isn't one of the implementation loop's ten statuses
   - **invalid count** — `implementation_verification_failures` or `product_verification_failures` isn't a non-negative integer

   Don't fix these automatically. Show the file and the problem, propose a fix (rename the file, correct the field) and edit once the user confirms.

6. **Acceptance criterion IDs.**

   ```bash
   python3 <skill-base-dir>/scripts/check_criteria.py
   ```

   Every acceptance criterion of a feature or technical ticket is written `- [ ] <ticket ID>-<n>: <criterion>`. Lists on stderr (exit code 1 if any):
   - **missing ID** — a criterion without an ID, in a ticket that is `ready` or beyond (`idea` and `clarifying` tickets aren't flagged: they're still being refined)
   - **duplicate ID** — the same ID used more than once in a ticket
   - **wrong prefix** — an ID whose prefix isn't the ticket's own ID (e.g. copied from another ticket)

   Missing IDs are fixed deterministically: show the user the tickets, then run `/pm-refine`'s numbering script on them (`python3 <skill-base-dir>/../pm-refine/scripts/number_criteria.py <ID> ...`). For duplicates and wrong prefixes, propose which criterion keeps the ID and remove the ID from the others (the script then numbers them), once the user confirms. Never renumber a criterion that already has a valid ID: checks in implementation tickets point at it.

7. **Ready statuses.** Run this only once step 3 reports no problems: unknown IDs and one-sided `blocks` / `blocked_by` pairs would make the result wrong.

   ```bash
   python3 <skill-base-dir>/scripts/sync_ready_status.py --dry-run
   ```

   It runs the repository's shared `scripts/sync_ready_status.py`. A ticket is `ready_but_blocked` while at least one of its blockers (from its `blocked_by` or another ticket's `blocks`) is neither `done` nor `deprecated`, and `ready` otherwise; no other status is touched. The fix is deterministic, so show the user the planned changes and apply them by running the script without `--dry-run`.

8. **Close the run**, if you opened one and `open` didn't print `"nested": true`:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py close
   ```

   It commits the fixes as one commit on the main branch and removes the worktree and its branch. Then `cd` back to the project root. If it refuses (a merge conflict, or uncommitted changes in the main working tree), tell the user why: the worktree is kept, and `/pm-status` lists it.

9. **Summarize** what was found and what was fixed.
