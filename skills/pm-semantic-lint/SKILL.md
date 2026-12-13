---
name: pm-semantic-lint
description: Read every product file (vision, tickets of any status, PDR/ADR decisions) and find problems only the content reveals — contradictions, duplicates, missing relationships, stale references — then fix them with the user. Token-heavy, unlike /pm-lint. Use when the user runs /pm-semantic-lint or asks to check product specs for contradictions, duplicates or inconsistencies.
---

# pm-semantic-lint

Finds inconsistencies in the *content* of the product files. `/pm-lint` checks structure with local scripts and costs no tokens; this skill reads and compares everything, so it is slow and token-heavy. Run the bundled script (path relative to this skill's base directory) from the project root; pass `--product-dir <path>` if the product directory isn't `./product`.

## Steps

1. **Structure first.** Run `/pm-lint`'s token-free checks:

   ```bash
   python3 <skill-base-dir>/../pm-lint/scripts/check_duplicates.py
   python3 <skill-base-dir>/../pm-lint/scripts/check_relations.py
   python3 <skill-base-dir>/../pm-lint/scripts/check_decisions.py
   ```

   If any of them reports a problem, tell the user and suggest running `/pm-lint` first: duplicate IDs and broken links make the semantic review unreliable. Continue only if the user wants to anyway.

2. **Read everything.**

   ```bash
   python3 <skill-base-dir>/scripts/corpus.py
   ```

   It prints an index (ID, kind, status, title, path) and then the full content of `product/vision.md`, every decision and every ticket, whatever its status, in a fixed order. Read all of it before judging anything.

3. **Find problems.** Compare the files against each other and keep track of the evidence for each finding: the exact sentences, quoted from each file involved.
   - **Contradiction:** two files require incompatible things (behaviour, limits, data, scope). Check open tickets against each other, against `done` tickets (shipped behaviour), against decisions, and against the vision.
   - **Duplicate / overlap:** two tickets describe the same work, or a large part of it.
   - **Missing relationship:** the bodies make a dependency, a replacement or a strong link obvious (e.g. "requires the export API from …"), but the frontmatter lacks the `blocks` / `blocked_by`, `supersedes` / `superseded_by` or `related_to` entry.
   - **Stale reference:** a ticket still relies on something a later decision changed, or on a `deprecated` ticket.

   A contradiction with a `done` ticket isn't always a mistake: the open ticket may be meant to change shipped behaviour. Then the finding is that it should declare `supersedes` (or the user should say so explicitly in its body).

   Don't report differences in wording, missing detail in early `idea` tickets, or matters of taste. Report only what you can back with quotes.

4. **Report.** List every finding before fixing anything, grouped by kind, most serious first. For each one give the IDs and titles involved, the quoted evidence and a one-line explanation. If nothing was found, say so and stop.

5. **Open a run.** From the project root:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py open semantic-lint
   ```

   It prints JSON with the `worktree` this run writes in, on its own branch: `cd` there, and run every later script and edit from it, never in the project root, so the main working tree stays clean (F-0025). `"resumed": true` means an interrupted run on that ticket was reopened, with its changes. `"nested": true` means you're already in an isolated worktree (an implementation worktree, or another skill's run): keep working there, and don't close the run at the end. Open it only once the user confirms a first fix: if nothing is fixed, open no run.

6. **Fix with the user.** Go through the findings one at a time. Propose a fix and apply it only once the user confirms; the user may also skip a finding. Typical fixes:
   - edit a ticket's body to remove the contradiction (never edit a decision's outcome: if a decision is wrong, capture a new `question` with `/pm-capture`)
   - add a missing relationship, always on both sides (`blocks` + `blocked_by`, `supersedes` + `superseded_by`, `related_to` on each ticket)
   - mark a duplicate as `deprecated`, with `superseded_by` pointing at the ticket that replaces it (and `supersedes` on that ticket)
   - capture an open question with `/pm-capture` when the right answer needs a decision, and link it with `blocks` to the tickets it holds up

7. **Tidy up.** If any fix changed a title, `blocks`, `blocked_by` or a status, run the deterministic follow-ups:

   ```bash
   python3 <skill-base-dir>/../pm-lint/scripts/sync_slugs.py
   python3 <skill-base-dir>/scripts/sync_ready_status.py
   ```

8. **Close the run**, if you opened one, whether the skill finished or the user stopped it partway, unless `open` printed `"nested": true`:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py close
   ```

   It commits the run's changes as one commit on the main branch (pass `--message "<text>"` to word it), gives a ticket or decision it created whose ID was taken on the main branch meanwhile the next free one (listed in `renumbered`: use the new ID from then on), and removes the worktree and its branch. Then `cd` back to the project root. If it refuses (a merge conflict, or uncommitted changes in the main working tree), tell the user why: the worktree is kept, and `/pm-status` lists it.

9. **Summarize** what was found, what was fixed and what was skipped.
