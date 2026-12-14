# Execution Plan - Module 5

## Files to change

### `links.py` (modify)
Fill in the four empty functions with their implementations:

1. `sign()` - Use Python's `hmac` and `hashlib` modules to compute HMAC-SHA256 and return as lowercase hex
2. `make_token()` - Concatenate the three parts with dots, call `sign()` on that payload, append the signature
3. `check_token()` - Validate form with regex and string checks, verify signature with `hmac.compare_digest()`, check expiry against now
4. `record_decision()` - Execute one UPDATE with WHERE clause including `status = 'manager_review'`, return whether rowcount is 1

This is the only application file that changes.

## Tests to write

No new test files. The locked tests in `tests/test_module5.py` verify all four functions:
- `test_the_signature_is_hmac_sha256_in_hex()` - tests `sign()`
- `test_a_good_link_works()` - tests `make_token()` and `check_token()` together
- `test_a_changed_letter_is_refused()` - tests `check_token()` signature validation
- `test_a_link_signed_with_another_key_is_refused()` - tests key sensitivity
- `test_a_badly_formed_token_is_refused()` - tests form validation
- `test_an_expired_link_is_refused()` - tests expiry logic
- `test_the_first_click_records_the_decision()` - tests `record_decision()` success case
- `test_a_second_click_changes_nothing()` - tests first-click-wins
- `test_a_claim_that_is_not_waiting_is_never_changed()` - tests the WHERE clause guard

## Tests to run

1. `uv run pytest tests/test_module5.py` - the module's tests
2. `uv run pytest` - all tests including earlier modules
3. `uv run approvals.py list` - shows waiting claims with links
4. `uv run approvals.py decide "<link>"` - records a decision from the terminal
5. `uv run check.py` - code quality checks

## What we will not do

- We will not modify `approvals.py`, `approval_pages.py`, or any other given file
- We will not change `tests/test_module5.py` (it's locked)
- We will not add web routes or change the manager's pages
- We will not modify how the secret key is stored or loaded
- We will not add logging or error messages to the four functions (they return structured data; callers decide what to log)
- We will not add transaction management to `record_decision()` (the caller owns the transaction)

## Work breakdown

This is one unit of work: implement the four functions in `links.py` to pass all tests. The functions are small and tightly coupled (they call each other), so they're built together.
