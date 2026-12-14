# Requirement Verification Questions - Module 5

## Question 1: Token validation order
When checking a token, what order should we validate things in?

A. Check signature first, then form, then expiry (recommended)  
B. Check form first, then signature, then expiry  
C. Check form first, then expiry, then signature  
D. Check expiry first to fail fast on old links  
E. Other (please describe)

**Recommendation:** B - Check the token's form first (claim ID pattern, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars) before doing the cryptographic work, then verify the signature, then check expiry. This fails fast on obviously malformed input without spending time on HMAC computation.

[Answer]: A

## Question 2: Empty or whitespace-only tokens
Should `check_token()` handle empty strings or whitespace-only input?

A. Return ("invalid", "", "") for empty/whitespace input (recommended)  
B. Let it fail naturally when parsing  
C. Raise an exception  
D. Other (please describe)

**Recommendation:** A - Return the invalid result tuple gracefully. The docstring shows this is the expected return format for invalid tokens, and `approvals.py` already strips the token before calling us.

[Answer]:A

## Question 3: Claim ID pattern validation
The docstring says "claim IDs look like EXP-0035". How strict should the pattern check be?

A. Must match exactly: EXP- followed by digits (recommended)  
B. Just check there's a hyphen somewhere  
C. Accept any non-empty string before the first dot  
D. Other (please describe)

**Recommendation:** A - The token format example and the test show "EXP-" followed by digits. This matches the pattern used elsewhere in the system. We should validate it strictly.

[Answer]:Must match exactly: EXP- followed by digits (recommended)

## Question 4: Row count interpretation in record_decision
The guarded UPDATE returns a row count. How should we interpret it?

A. rowcount == 1 means first click (this one succeeded), rowcount == 0 means already decided (recommended)  
B. rowcount > 0 means first click  
C. Check if rowcount is not None  
D. Other (please describe)

**Recommendation:** A - SQLite's UPDATE returns exactly 1 if one row matched all WHERE conditions and was updated, or 0 if no row matched. Since claim_id is the primary key, we can't have more than one match, so 1 means this click won, 0 means someone already decided.

[Answer]:rowcount == 1 means first click (this one succeeded), rowcount == 0 means already decided (recommended)

## Assumptions

1. **Token format is fixed**: The token format `claim_id.decision.expiry.signature` has exactly four parts separated by dots, as specified in the docstring.

2. **Decision values**: Only "approve" and "reject" are valid decision values, as shown in `approvals.py` DECISIONS dictionary and the tests.

3. **Expiry is Unix timestamp**: The expiry is seconds since 1970 (Unix epoch) in UTC, as integers, as shown in the test constants and `approvals.py`.

4. **Signature encoding**: The signature is lowercase hexadecimal (a-f, not A-F), as the test verifies and the docstring specifies "64 lower-case hexadecimal characters".

5. **UTF-8 encoding for signature**: The payload string is encoded as UTF-8 bytes before computing HMAC, as this is Python's standard and the test expects specific hex outputs.

6. **Status values**: The only status we check in the WHERE clause is 'manager_review', and we update to either 'approved' or 'rejected' as the new_status parameter.

7. **No validation of new_status**: The `record_decision()` function trusts its caller to pass valid status values ('approved' or 'rejected'); it doesn't validate them since `approvals.py` controls the values.

8. **Timing-safe comparison**: We use `hmac.compare_digest()` for all signature comparisons to prevent timing attacks that could reveal information about the secret key.
