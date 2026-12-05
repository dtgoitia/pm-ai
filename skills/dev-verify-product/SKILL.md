---
name: dev-verify-product
description: Verify that the implementation satisfies the product ticket's acceptance criteria — run every check, judge the criteria that can't be checked, report the uncovered ones — and record the outcome in the Product verification notes. A step of the implementation loop driven by /dev-implement; runs only on an implementation ticket at `verifying_product` and stops at `product_verified`. Use when the loop reaches product verification, or the user runs /dev-verify-product <product ticket ID>.
---

# dev-verify-product

The "verify product" step of the implementation loop (PDR-0006). It makes sure the current implementation satisfies the product ticket's **acceptance criteria**, and records the outcome in the **Product verification notes** of `product/implementations/<product ticket ID>.md` (PDR-0007, PDR-0008). Run the bundled script (path relative to this skill's base directory) from the project root, or from the implementation's worktree; pass `--product-dir <path>` if the product directory isn't `./product`.

The argument is the product ticket's ID (e.g. `F-0017`).

## Steps

1. **Start.**

   ```bash
   python3 <skill-base-dir>/scripts/verify_product.py start <ID>
   ```

   It clears the Product verification notes (only this run's outcome counts) and prints JSON: the product ticket's acceptance `criteria` and the `checks` of the Proposed implementation. If it refuses (the ticket isn't at `verifying_product`, or there's no implementation ticket), say so and stop: this skill only runs as that step of the loop.

2. **Run the checks.**

   ```bash
   python3 <skill-base-dir>/scripts/verify_product.py run-checks <ID>
   ```

   It runs every check and gives a verdict per criterion:
   - `met`: all its checks exit 0. A passing check is trusted: don't second-guess it.
   - `unmet`: one of its checks fails (`failed_checks`).
   - `judge`: marked as not deterministically checkable. Judge it yourself against the implementation, without asking the user: met or unmet, and why.
   - `uncovered`: neither checked nor marked. An error: the design missed it.

3. **Record the outcome.** One list item per unmet or uncovered criterion, starting with its ID, saying the failing check or the reason it was judged unmet, and what's missing, so `/dev-design` can revise the design from it; or exactly `No errors found` when every criterion is met. Then list every judged criterion with its verdict:

   ```bash
   python3 <skill-base-dir>/scripts/verify_product.py write-notes <ID> <<'NOTES'
   - F-0017-3: `<command>` fails: <what's missing>
   - F-0017-5: neither checked nor marked as not deterministically checkable

   Judged rather than checked:

   - F-0017-4: met: <why>
   NOTES
   ```

   It replaces the notes and refuses malformed ones (empty, prose outside list items, items without a criterion ID, a judged criterion missing from the list). Leave out the judged list only when no criterion is marked as not deterministically checkable.

   Change nothing else: not the code, the tasks, the Proposed implementation, the Implementation verification notes or the product ticket. Don't ask the user.

4. **Finish.**

   ```bash
   python3 <skill-base-dir>/scripts/verify_product.py finish <ID>
   ```

   It moves the implementation ticket to `product_verified` and stops there: don't start another step. `/dev-implement` reads the notes, and either ends the loop or sends it back to design (PDR-0010, PDR-0011).

5. **Report** the outcome: "No errors found" or the unmet criteria, and the judged ones.
