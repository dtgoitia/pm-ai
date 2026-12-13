---
name: pm-capture
description: Capture a new product idea as a ticket (feature, technical requirement, open question, or bug) under product/tickets/. Use when the user runs /pm-capture or wants to log/capture/record a new product idea, requirement, question, or bug.
---

# pm-capture

Guides the user to turn a raw idea into a new product ticket file in `product/tickets/`.

## Ticket types

| Type        | Prefix | What it is                                              | Examples                                                             |
|-------------|--------|---------------------------------------------------------|----------------------------------------------------------------------|
| `feature`   | `F`    | A capability a user sees                                | "export reports as CSV", "support dark mode"                         |
| `technical` | `T`    | A non-functional requirement                            | "add rate limits to the API", "migrate DB to Postgres 17"            |
| `question`  | `Q`    | An open issue that must be resolved to unblock work     | "should we support multi-tenant accounts?", "sync or async exports?" |
| `bug`       | `B`    | Behaviour that diverges from what's expected            | "saving crashes on an empty file", "export drops the last row"      |

## Steps

1. **Get the idea.** If the user didn't describe it when invoking the skill, ask them to describe it in their own words.

2. **Classify it.** Ask the user clarifying questions until the type is unambiguous. Useful probes:
   - Would an end user notice or interact with this directly? → likely `feature`
   - Is it about how the system works (performance, security, scalability, infrastructure, maintainability) rather than what it does? → likely `technical`
   - Is it an undecided choice or unknown that blocks other work, whose outcome is a decision (PDR/ADR) rather than code? → likely `question`
   - Does the system already behave differently from what's expected? → likely `bug`. A bug isn't implemented: `/dev-debug` finds its cause and creates the feature or technical ticket that fixes it.

   Propose the type you think fits and why, and have the user confirm it. Do not create the ticket until the type is confirmed.

3. **Pick a title.** Propose a short, descriptive title to the user, and allow the user adjust it or accept it.

4. **Open a run.** From the project root:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py open capture
   ```

   It prints JSON with the `worktree` this run writes in, on its own branch: `cd` there, and run every later script and edit from it, never in the project root, so the main working tree stays clean (F-0025). `"resumed": true` means an interrupted run on that ticket was reopened, with its changes. `"nested": true` means you're already in an isolated worktree (an implementation worktree, or another skill's run): keep working there, and don't close the run at the end.

5. **Generate the ID.** Run the bundled script (path relative to this skill's base directory) from the run's worktree:

   ```bash
   python3 <skill-base-dir>/scripts/next_id.py <feature|technical|question|bug> --title "<title>"
   ```

   It prints the next free ID (e.g. `F-0003`) on the first line and the ticket file name (e.g. `F-0003-export-reports-as-csv.md`) on the second. Pass `--product-dir <path>` if the product directory isn't `./product`. If it reports that `product/` doesn't exist, suggest running `/pm-init` first.

   Record the ticket as the run's, so an interrupted capture can be found and resumed by its ID:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py ticket <ID>
   ```

6. **Create the ticket.** Read the template and write it to `product/tickets/<file name printed by the script>` — use it verbatim, since `/pm-lint` renames files that don't match it:
   - a bug: `<skill-base-dir>/templates/bug.md`, which already has `type: bug` and `status: reported` (a bug starts at `reported`, not `idea`), and the sections Steps to reproduce, Expected vs. actual behaviour, Findings, Open questions and Notes / history. Leave Findings empty: `/dev-debug` writes it.
   - any other type: `<skill-base-dir>/templates/ticket.md`, with `type` set to the confirmed type and `status: idea`.

   Fill in:
   - `id`: the generated ID
   - `title`: the agreed title
   - `created_at`: the current timestamp in ISO 8601 with UTC offset (e.g. `date -Iseconds`)
   - body sections: whatever the user already said about the idea; leave the rest for `/pm-refine`. Don't invent requirements.

   If you wrote acceptance criteria, number them (a bug has none):

   ```bash
   python3 <skill-base-dir>/scripts/number_criteria.py <ID>
   ```

   It gives each criterion of a feature or technical ticket an ID (`- [ ] <ID>-<n>: …`); question tickets are left alone.

7. **Close the run**, whether the skill finished or the user stopped it partway, unless `open` printed `"nested": true`:

   ```bash
   python3 <skill-base-dir>/scripts/pm_run.py close
   ```

   It commits the run's changes as one commit on the main branch (pass `--message "<text>"` to word it), gives a ticket or decision it created whose ID was taken on the main branch meanwhile the next free one (listed in `renumbered`: use the new ID from then on), and removes the worktree and its branch. Then `cd` back to the project root. If it refuses (a merge conflict, or uncommitted changes in the main working tree), tell the user why: the worktree is kept, and `/pm-status` lists it.

8. **Confirm.** Tell the user the ticket's ID (the new one if `close` renumbered it) and file path. For a bug, suggest `/dev-debug <ID>` as the next step.
