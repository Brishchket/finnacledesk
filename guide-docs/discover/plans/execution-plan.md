# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Fill the body of `call_gemini()`
**What changes**: Replace the `raise NotImplementedError(...)` line with the implementation.

**What stays the same**: 
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition
- The `@traceable` decorator line
- The function signature and docstring

**Implementation approach**:
1. Wrap the Gemini API call in a retry decorator from tenacity
2. Time the entire operation (including retries) using `time.time()`
3. Create the Gemini client with the API key from environment
4. Call `generate_content()` with the model, message text, and system instruction
5. Extract the reply text (or empty string if none) and token counts from the response
6. Return a dict with `reply`, `usage_metadata`, and `duration`
7. If all retries fail, catch the exception and raise `GeminiAPIError` with a short message

## Tests to Run

### 1. Unit tests - `uv run pytest tests/test_module1.py`
These use a fake Gemini client, so no API key is used:
- `test_it_returns_the_answer` - verifies reply field
- `test_it_returns_the_real_token_counts` - verifies token counts structure
- `test_it_sends_the_question_and_the_instruction` - verifies API call format
- `test_it_reports_how_long_the_call_took` - verifies duration field
- `test_a_failure_is_retried` - verifies retry on failure
- `test_it_gives_up_after_three_attempts` - verifies max 3 attempts
- `test_live_gemini_answers` - skipped unless `RUN_LIVE=1`

**Expected result**: All tests pass, summary shows "6 passed, 1 skipped"

### 2. CLI test - `uv run ask.py "What is FinnacleDesk?" --as E012`
Calls the real Gemini API to verify end-to-end flow.

**Expected result**: JSON output with:
- A reply field containing Gemini's answer
- Usage field with token counts > 0 (input_tokens, output_tokens, total_tokens)

### 3. Full system check - `uv run check.py`
Runs all 7 checks including endpoints and handler integration.

**Expected result**: All checks PASS

## What This Plan Does NOT Do

1. **Does not modify the given files**: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or the locked test file `tests/test_module1.py` all stay exactly as they are

2. **Does not add conversation history**: Module 1 handles single messages only; conversation memory is for Module 3

3. **Does not add image support**: The handler already rejects images; `call_gemini()` only handles text

4. **Does not add extra features**: No logging enhancements, no custom error handling beyond what's specified, no optimization

5. **Does not modify library versions**: The versions in `pyproject.toml` stay as given

6. **Does not create new test files**: The existing tests are sufficient (though we could add extra tests in a new file if needed)

## Work Units

This is **one unit of work**:
- Fill in the `call_gemini()` function body in `gemini_client.py`
- Run all three test types to verify it works
