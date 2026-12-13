# Code Generation Plan: Module 4 — decide_claim()

## Steps

- [x] **Step 1:** Import `datetime` at the top of `claim_rules.py` if not already present.

- [x] **Step 2:** Parse the expense_date string to a `datetime.date` object using `date.fromisoformat()`.

- [x] **Step 3:** Build the duplicate detection set from `earlier_claims`:
  - Create an empty set for (vendor, date) pairs.
  - For each earlier claim, normalize the vendor: `vendor.strip().lower()` and collapse multiple spaces with `" ".join(vendor.split())`.
  - Add the tuple `(normalized_vendor, expense_date)` to the set.

- [x] **Step 4:** Normalize the current claim's vendor the same way for comparison.

- [x] **Step 5:** Check FIN-001 (meal limit):
  - Look up `claim["grade"]` in `rules["meal_limit"]`.
  - If the grade is not in the dict, the check fails (passed=False).
  - If found, check if `claim["amount"] <= limit`. Pass if true, fail if false.
  - Record: rule_id="FIN-001", name="Meal limit for grade", checked="amount X against meal limit Y for grade Z", passed=True/False.

- [x] **Step 6:** Check FIN-003 (deadline):
  - Calculate age: `(today - expense_date).days`.
  - Check if `age <= rules["max_age_days"]`.
  - Record: rule_id="FIN-003", name="Expense within deadline", checked="expense date X is Y days old, deadline is Z days", passed=True/False.

- [x] **Step 7:** Check FIN-008 (duplicate):
  - Check if `(normalized_vendor, expense_date)` is in the duplicate set.
  - If in set, it's a duplicate (passed=False). Otherwise passed=True.
  - Record: rule_id="FIN-008", name="Not a duplicate", checked="vendor X on date Y" (with duplicate status), passed=True/False.

- [x] **Step 8:** Determine the decision:
  - If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008".
  - Else if FIN-003 failed (deadline): decision="refused", decided_by="FIN-003".
  - Else if FIN-001 failed (over limit or unknown grade): decision="manager_review", decided_by="".
  - Else all passed: decision="approved", decided_by="AUTO-001".

- [x] **Step 9:** Return the result dict with decision, decided_by, and the list of three checks.

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` to verify all tests pass.

- [x] **Step 11:** Run `uv run pytest` to verify no regression in earlier tests.

- [x] **Step 12:** Run the integration test with RC-14.png and verify automatic approval.

- [x] **Step 13:** Run `uv run check.py` to verify code quality.
