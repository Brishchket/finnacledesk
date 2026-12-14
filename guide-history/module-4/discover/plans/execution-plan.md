# Execution Plan: Module 4 — decide_claim()

## Files to Change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation:

1. **Parse the expense date** from string to `datetime.date` for comparison.
2. **Build the duplicate detection set** once from `earlier_claims`: normalize each vendor (strip, lowercase, collapse spaces) and pair it with its date.
3. **Check FIN-001 (meal limit):** Look up the grade in `rules["meal_limit"]`. If not found, the check fails. If found, compare amount <= limit.
4. **Check FIN-003 (deadline):** Calculate `(today - expense_date).days` and compare to `rules["max_age_days"]`.
5. **Check FIN-008 (duplicate):** Normalize the claim's vendor and check if `(normalized_vendor, expense_date)` is in the set.
6. **Determine decision:** If FIN-008 fails (duplicate), return refused/FIN-008. Else if FIN-003 fails (deadline), return refused/FIN-003. Else if FIN-001 fails (over limit or unknown grade), return manager_review/"". Else all pass, return approved/AUTO-001.
7. **Return the result dict** with decision, decided_by, and checks (each with rule_id, name, checked, passed).

## Tests to Write

No new tests. The locked tests in `tests/test_module4.py` are comprehensive and will verify the implementation.

## What We Will Not Do

- **No new files:** Only `claim_rules.py` changes.
- **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and the locked test file remain unchanged.
- **No extra features:** No logging, no validation of input formats beyond what's needed for the three rules, no additional rules.
- **No optimization beyond the requirement:** The duplicate set is built once as required; no caching across calls (the function is stateless).

## Order of Work

1. Implement `decide_claim()` in `claim_rules.py`.
2. Run `uv run pytest tests/test_module4.py` to verify all tests pass.
3. Run `uv run pytest` to confirm no earlier tests broke.
4. Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`.
5. Run `uv run check.py` to verify code quality.
