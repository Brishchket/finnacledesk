# Code Generation Plan - Module 5

## Steps to implement

### Step 1: Import the required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for claim ID pattern validation

### Step 2: Implement sign()
- [x] Encode the payload string as UTF-8 bytes
- [x] Use `hmac.new(key, payload_bytes, hashlib.sha256)` to compute the HMAC
- [x] Call `.hexdigest()` to get the lowercase hexadecimal string
- [x] Return the hex string (automatically 64 characters for SHA-256)

### Step 3: Implement make_token()
- [x] Concatenate `claim_id`, `decision`, and `str(expires_at)` with dots to form the payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `payload + "." + signature`

### Step 4: Implement check_token() - form validation
- [x] Strip whitespace from the token and handle empty input by returning `("invalid", "", "")`
- [x] Split the token by dots and verify there are exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and signature from the parts
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str contains only digits using `.isdigit()`
- [x] Validate signature is exactly 64 characters and all are hex digits (0-9, a-f)
- [x] If any validation fails, return `("invalid", "", "")`

### Step 5: Implement check_token() - signature validation
- [x] Reconstruct the payload from the first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Call `sign(payload, key)` to compute the expected signature
- [x] Compare using `hmac.compare_digest(expected_signature, signature)` (timing-safe comparison)
- [x] If signatures don't match, return `("invalid", "", "")`

### Step 6: Implement check_token() - expiry validation
- [x] Convert expiry_str to an integer
- [x] Compare `now >= expiry` (at or after expiry means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 7: Implement record_decision()
- [x] Execute a single UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Pass parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Get the cursor returned from execute()
- [x] Check `cursor.rowcount == 1` to determine if a row was updated
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Do not commit (the caller manages the transaction)

### Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` to verify all earlier tests still pass
- [x] Run `uv run check.py` to verify code quality

## Implementation notes

**Timing safety:** We use `hmac.compare_digest()` instead of `==` for signature comparison. Regular string comparison would return early when it finds the first mismatched character, and an attacker could measure the response time to figure out how much of a forged signature was correct. `hmac.compare_digest()` takes constant time regardless of where the difference is.

**Atomic first-click-wins:** The WHERE clause `claim_id = ? AND status = 'manager_review'` means the UPDATE only succeeds if the claim is still waiting. The first click changes the status, so the second click's WHERE clause finds no matching row. The database serializes these UPDATEs, so even simultaneous clicks are processed one at a time, and only one succeeds.

**No commit in record_decision():** We don't call `conn.commit()` because `approvals.py` wraps our call in a transaction that also updates the `approval_requests` table. If we committed, we'd end that transaction early and the caller's remaining work would be in a new transaction.
