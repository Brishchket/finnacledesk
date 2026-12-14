# Audit Trail: Module 4

## Start, 2026-12-13T09:49:23Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing code, tests, and checklists. Created the guide-docs structure.
**Decision:** Starting Module 4 from the beginning with requirements questions next.

## Requirements, 2026-12-13T09:51:02Z
**Student said:** "proceed"
**Done:** Wrote six requirements verification questions covering duplicate scope, vendor normalization, date comparison, multiple failures, unknown grades, and check details. Listed five assumptions.
**Decision:** Waiting for answers to the questions.

## Requirements, 2026-12-13T10:01:06Z
**Student said:** "proceed"
**Done:** Filled in all answers as recommended (A for all six questions). Wrote requirements.md with the goal, six functional requirements (three rules, decision logic, pure function), four guardrails (safe defaults, duplicate precedence, date safety, vendor normalization), and how each is tested.
**Decision:** Waiting for approval of the requirements.

## Execution Plan, 2026-12-13T10:05:46Z
**Student said:** "proceed"
**Done:** Wrote execution-plan.md. One file changes (claim_rules.py), implementing decide_claim() with the three rules. No new tests (the locked tests are complete). Listed what we will not do (no new files, no changes to given files, no extra features).
**Decision:** Waiting for approval of the execution plan.

## Code Generation Plan, 2026-12-13T10:08:16Z
**Student said:** "proceed"
**Done:** Wrote code-generation-plan.md with 13 steps: parse date, build duplicate set with normalized vendors, check FIN-001/003/008, determine decision based on which rules passed, return result dict, then run all tests.
**Decision:** Waiting for approval of the code generation plan.

## Code and Test Run, 2026-12-13T10:13:54Z
**Student said:** "proceed"
**Done:** Implemented decide_claim() in claim_rules.py with all three rules. Ran all tests successfully: module 4 tests (11 passed), all tests (43 passed), integration test with RC-14 (approved AUTO-001), and check.py (8/8 passed).
**Decision:** Waiting for student to run the done checks on the module 4 page, then approval to finish.

## Finish, 2026-12-13T10:30:21Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Updated guide-state.md to show Finish stage and completed stages. Running git add and key check.
**Decision:** About to stage files, check for keys, and commit.

## Finish, 2026-12-13T10:31:02Z
**Student said:** (continuing)
**Done:** Staged all files. Key check found nothing (exit code 1, no matches). Committed with message "Module 4: deciding a claim in code" (commit 1d11946). Working tree is clean.
**Decision:** Module 4 complete.
