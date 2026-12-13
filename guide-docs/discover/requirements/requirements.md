# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review. The function applies three finance rules in plain Python—no AI call, no files, no database—so the decision cannot be manipulated by text on a receipt. This is the core protection: a model can be fooled, but code that checks facts cannot.

## Functional Requirements

### FR-1: Apply three rules in order
The function checks FIN-001 (meal limit), FIN-003 (deadline), and FIN-008 (duplicate) against the claim. All three checks run, recording what was compared and whether each passed. If any rule fails, the claim cannot be automatically approved.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` and `test_each_check_says_what_was_compared` verify that all three checks appear in the result with `checked` and `passed` fields.

### FR-2: FIN-001 meal limit by grade
The claim's amount must be at or under the meal limit for the employee's grade. At the limit passes; one rupee over goes to manager review. If the grade has no known limit, the claim goes to manager review (never to approval).

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, and `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-3: FIN-003 deadline
The claim's expense_date must be at most `max_age_days` calendar days before today. 30 days passes; 31 days is refused with `decided_by` "FIN-003". Dates are compared as `datetime.date`, never as text.

**Test:** `test_thirty_days_old_passes` (expense 2026-11-09, today 2026-12-09) and `test_thirty_one_days_old_is_refused_by_fin_003` (expense 2026-11-08).

### FR-4: FIN-008 duplicate detection
A claim is a duplicate if an earlier claim from this employee has the same vendor and expense_date. Vendors match ignoring capitals, leading/trailing spaces, and collapsing multiple spaces to one (so "Cafe  Aroma " equals "CAFE AROMA"). Build a set of normalized (vendor, date) pairs once from `earlier_claims`, making each check a single lookup. A duplicate is refused with `decided_by` "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, and `test_a_duplicate_wins_over_the_deadline` (duplicate takes precedence over deadline failure).

### FR-5: Decision logic
Return `{"decision": ..., "decided_by": ..., "checks": [...]}`:
- "refused" with `decided_by` "FIN-008" if duplicate, else "FIN-003" if past deadline (first failure wins).
- "approved" with `decided_by` "AUTO-001" only if all three rules pass.
- "manager_review" with `decided_by` "" for anything not clearly approved or refused (over limit, unknown grade, any other issue).

**Test:** All test functions verify the correct `decision` and `decided_by` pair.

### FR-6: Pure function
`decide_claim()` is pure: no AI, no file I/O, no database, no clock. Everything it needs arrives as arguments (claim dict, rules dict, earlier_claims list, today date). This makes it testable and secure—no external state can change the decision.

**Test:** All module 4 tests run without keys, files, or database setup.

## Guardrails

**G-1: Safe defaults.** Anything unclear or missing (empty grade, grade not in rules, amount missing) goes to "manager_review", never "approved". Code enforced: before checking the meal limit, verify the grade exists in `rules["meal_limit"]`; if not, the check fails.

**G-2: Duplicate precedence.** If a claim is both a duplicate and past the deadline, the duplicate refusal wins (FIN-008 over FIN-003). Code enforced: check duplicates last but report the first refusal, so the final decision logic picks FIN-008 when both fail.

**G-3: Date safety.** Dates are compared as `datetime.date` objects, never as strings. Code enforced: parse `expense_date` with `date.fromisoformat()` or equivalent before comparison.

**G-4: Vendor normalization consistency.** Vendor comparison is case-insensitive with normalized spaces: `vendor.strip().lower()` and collapse multiple spaces with `" ".join(vendor.split())`. Code enforced: normalize once when building the earlier_claims set and once for the current claim's vendor.

## How Requirements Are Tested

- **Unit tests:** `uv run pytest tests/test_module4.py` covers all three rules, edge cases (at limit, one over, 30 vs 31 days, duplicate matching), and decision logic.
- **Integration:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` files a claim and verifies "Approved automatically (AUTO-001)" appears in the output.
- **Quality checks:** `uv run check.py` confirms code style and structure.
- **Regression:** `uv run pytest` runs all earlier module tests to ensure nothing broke.
