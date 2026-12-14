# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that enable secure manager approval links with cryptographic signatures and ensure only the first click on a link records a decision, even if multiple clicks arrive simultaneously.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` computes an HMAC-SHA256 signature of the payload string (encoded as UTF-8) using the given key, and returns it as 64 lowercase hexadecimal characters.

**Test:** The locked test `test_the_signature_is_hmac_sha256_in_hex()` verifies the exact hex output for a known payload and key, checks that different payloads or keys produce different signatures, and confirms all characters are lowercase hex digits (0-9, a-f).

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` creates a token in the format `claim_id.decision.expires_at.signature`, where the signature is the result of `sign()` applied to the first three parts joined by dots.

**Test:** The locked test `test_a_good_link_works()` verifies the token starts with the claim ID and decision, has exactly three dots, and that `check_token()` accepts it.

### FR3: Token validation
`check_token(token, key, now)` validates a token and returns a tuple `(outcome, claim_id, decision)`:

- **Form check**: The token must have exactly four parts separated by dots. The claim ID must match the pattern EXP- followed by digits. The decision must be "approve" or "reject". The expiry must be digits only. The signature must be exactly 64 hexadecimal characters (0-9, a-f).

- **Signature check**: Reconstruct the payload from the first three parts, compute its HMAC-SHA256 with the key, and compare with the token's signature using `hmac.compare_digest()` (never `==`) to prevent timing attacks. If they don't match, the token is invalid.

- **Expiry check**: If `now` is greater than or equal to the expiry timestamp, the token is expired.

- **Return values**: 
  - `("ok", claim_id, decision)` if all checks pass
  - `("expired", claim_id, decision)` if the signature is valid but the token has expired
  - `("invalid", "", "")` if the form is wrong or the signature doesn't match

**Test:** The locked tests verify that good tokens work, any single character change is refused, tokens signed with a different key are refused, badly formed tokens return invalid, and expired tokens (where now >= expiry) return expired.

### FR4: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` records the manager's decision by updating the claim's status to `new_status` and setting `decided_by` to 'manager', but only if the claim's status is currently 'manager_review'. It returns `True` if this click was first (the update succeeded), `False` if the decision was already recorded (the update changed nothing).

The implementation uses a single guarded UPDATE statement with a WHERE clause that includes both `claim_id = ?` AND `status = 'manager_review'`. The cursor's row count reveals whether the update matched a row: 1 means this click won, 0 means someone already decided. This approach is safe even if two clicks arrive at the same moment, because only one will find the row still in 'manager_review' status.

The function does not commit; `approvals.py` manages the transaction.

**Test:** The locked tests verify that the first click records the decision with status 'approved' or 'rejected' and decided_by 'manager', a second click (even with a different decision) returns False and changes nothing, and a claim not in 'manager_review' status is never changed.

## Guardrails

### G1: Unforgeability
No one can create a valid token or alter an existing one without knowing the secret key. The HMAC-SHA256 signature cryptographically binds the claim ID, decision, and expiry together. Changing any character breaks the signature, and `check_token()` rejects it.

**Enforcement:** `sign()` uses Python's `hmac` module with SHA-256. `check_token()` recomputes the signature and compares it with `hmac.compare_digest()`, which is timing-safe (the comparison time doesn't reveal how many characters matched, preventing attackers from guessing the signature byte by byte).

### G2: Single decision
Once a manager decides on a claim, that decision is permanent. No second click, even on a valid link, can change it. Even if two browsers click Approve and Reject at the same moment, only one decision is recorded.

**Enforcement:** `record_decision()` uses one atomic UPDATE with `WHERE status = 'manager_review'`. The database processes UPDATEs serially. The first to execute changes the status from 'manager_review' to 'approved' or 'rejected', so the second finds no matching row and updates nothing. The row count tells the caller which click won.

### G3: Key secrecy
The signing key never appears in logs, test output, or version control. Only `approvals.py` reads it from `data/approval.key`, which is already in `.gitignore`.

**Enforcement:** Our functions in `links.py` receive the key as a parameter and use it only for HMAC computation. They never print, log, or return it. `check.py` and the Finish checklist verify that the key file is never staged for commit.

## Testing Summary

All requirements are verified by the locked tests in `tests/test_module5.py`, plus the success criteria:

1. Module 5 tests pass: `uv run pytest tests/test_module5.py`
2. All earlier tests still pass: `uv run pytest`
3. A waiting claim shows links: `uv run approvals.py list`
4. The first click records, the second doesn't: `uv run approvals.py decide "<link>"`
5. Code quality: `uv run check.py`
