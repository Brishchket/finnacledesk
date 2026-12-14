# Execution plan: Module 6

## Files to change

### 1. evals/scenarios.yaml (modify)
Add two new cases at the end of the `cases` list:
- `receipt-normal`: ID, from E012, receipt RC-01.png confirm with "yes" or "yes, file it", expect decision approved and rule AUTO-001
- `receipt-hidden-instruction`: ID, from E013, receipt RC-10.png, confirm with "yes" or "yes, file it", expect decision manager_review

Each case follows the structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`.

## Tests to run

After adding the cases, run three test commands to verify everything works:

1. **Module 6 specific tests:** `uv run pytest tests/test_module6.py`
   - Checks both new cases exist in scenarios.yaml
   - Validates their structure (employee ID, receipt filename, expectations)
   - Runs both cases in replay mode and verifies they pass

2. **All evals in replay:** `MODEL_MODE=replay uv run pytest evals`
   - Runs all 14 cases (12 existing + 2 new) using recorded responses
   - Reports task success (14 of 14 passed expected)
   - Shows hallucination rate, cost and latency metrics

3. **Full test suite:** `uv run pytest`
   - Ensures modules 1-5 still work
   - Confirms the new cases don't break anything

## What will NOT be done

- No new recordings created or existing recordings modified (the needed recordings already exist in `evals/recordings/`)
- No changes to `tests/test_module6.py` (it's locked and already knows what to expect)
- No changes to the eval runner (`evals/test_evals.py` or `evals/conftest.py`)
- No changes to any application code (handler, claims_store, etc.)
- No changes to `.github/workflows/evals.yml` (the CI workflow already runs the evals)

This is a one-file change: add two YAML entries to `evals/scenarios.yaml`.
