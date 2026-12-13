---
name: dev-debug
description: Investigate a bug ticket (B-nnnn) — reproduce it, find why the behaviour diverges from what's expected, record the divergence and its cause in the bug's Findings, and create the feature or technical ticket that fixes it, linked through related_to; the bug then ends at `understood`. It never fixes the code itself. Use when the user runs /dev-debug <bug ID>, or asks to debug, investigate or find the cause of a bug.
---

# dev-debug

Investigates a bug ticket in `product/tickets/` (F-0023, PDR-0013). A bug isn't implemented: its purpose is to understand why the behaviour diverges from what's expected, document that in the bug ticket itself, and create the ticket that corrects the divergence. The bug stays as a record of the divergence, so the bugs can later be analysed together for patterns. Run the bundled script (path relative to this skill's base directory) from the project root; pass `--product-dir <path>` if the product directory isn't `./product`.

A bug goes `reported` → `debugging` → `understood` (or `deprecated` from any status, with `/pm-deprecate`). Never set these statuses or the `related_to` links by hand: the script does.

## Steps

1. **Pick the bug.** If the user didn't give an ID, run `/pm-status`: its **To debug** section lists the `reported` bugs, the first one being the next to investigate. Confirm the bug with the user.

2. **Start.**

   ```bash
   python3 <skill-base-dir>/scripts/debug_ticket.py start <ID>
   ```

   It moves a `reported` bug to `debugging`, and resumes a bug already `debugging` as is. It refuses any other status, and any ticket that isn't a bug: say so and stop. To see where a resumed bug stands:

   ```bash
   python3 <skill-base-dir>/scripts/debug_ticket.py check <ID>
   ```

   It prints the bug's status, whether its Findings are written, and its fix tickets.

3. **Investigate.** Read the bug's **Steps to reproduce** and **Expected vs. actual behaviour**, reproduce it when you can, and read the code involved until you know why the behaviour diverges. Write tests or scripts in a scratch directory if they help, but **never fix the code**: the fix goes through its own ticket and `/dev-implement`. If the bug can't be reproduced or the expected behaviour is unclear, ask the user; write what's still unknown under the bug's **Open questions**, and stop with the bug at `debugging` (resume later with `/dev-debug <ID>`).

4. **Write the findings.** Show the user what you found (the divergence and what causes it, with the files and lines involved), then write it:

   ```bash
   python3 <skill-base-dir>/scripts/debug_ticket.py findings <ID> <<'FINDINGS'
   <the divergence and its cause>
   FINDINGS
   ```

   It replaces the body of the bug's **Findings** section, so writing again replaces earlier findings.

5. **Create the fix ticket.** With the user, decide its type and title:
   - a **feature** ticket when the divergence is user-visible;
   - a **technical** ticket when it is non-functional (performance, security, infrastructure, maintainability).

   ```bash
   python3 <skill-base-dir>/scripts/debug_ticket.py fix <ID> <feature|technical> --title "<title>" <<'PROBLEM'
   <the problem the fix ticket solves, pointing at the bug>
   PROBLEM
   ```

   It creates the ticket the way `/pm-capture` does (next ID, its template, `status: idea`, the text as its Problem) and links it to the bug with `related_to` on both tickets. Don't invent its requirements: refining it is `/pm-refine`'s job.

6. **Finish.**

   ```bash
   python3 <skill-base-dir>/scripts/debug_ticket.py finish <ID>
   ```

   It moves the bug to `understood`, its final status, and refuses while the Findings are empty or no feature or technical ticket is related to it.

7. **Report** the bug's cause in a line or two, the fix ticket's ID and title, and the next step: `/pm-refine <fix ticket ID>`, then `/dev-implement`.
