# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` to connect FinnacleDesk to Google's Gemini API. The function must call Gemini with one question, return the answer with real token counts for cost tracking, and retry automatically when Gemini is busy.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini it's a help desk)

**Test**: `test_it_sends_the_question_and_the_instruction` verifies the call structure.

### FR2: Return Answer and Token Counts
Return a dict with three fields:
- `reply`: The text from Gemini's response, or `""` if Gemini returns no text
- `usage_metadata`: A dict with `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata.prompt_token_count`, `candidates_token_count`, `total_token_count`
- `duration`: The total seconds the call took, including any retries and waits

LangSmith reads these token counts to calculate the cost of each call, so they must be the real numbers Gemini reports, never estimated.

**Test**: `test_it_returns_the_answer` checks the reply, `test_it_returns_the_real_token_counts` checks the tokens, `test_it_reports_how_long_the_call_took` checks the duration.

### FR3: Retry Failed Calls
If `generate_content()` raises any exception, try again, up to 3 attempts total. Use tenacity with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` so the waits grow: approximately 1 second, 2 seconds, 4 seconds. This handles temporary issues like "503 service overloaded" or rate limits.

If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts".

**Test**: `test_a_failure_is_retried` checks that one failure leads to a second attempt, `test_it_gives_up_after_three_attempts` checks that 3 failures raise `GeminiAPIError`.

## Guardrails

### G1: API Key Security
The API key is read from the environment using `os.getenv("GEMINI_API_KEY")` only. The key must never be printed to logs, written to any file, or included in error messages.

**How enforced**: 
- Use `os.getenv("GEMINI_API_KEY")` to read the key
- Never call `print()` or `logger` with the key
- The finish checklist includes a grep command that searches staged files for key patterns and must find nothing

**Test**: Manual verification at Finish stage with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (must print nothing).

### G2: Preserve LangSmith Tracing
The `@traceable` decorator above `call_gemini()` sends each call's details to LangSmith for cost tracking and debugging. It must remain unchanged.

**How enforced**: 
- Don't modify or remove the `@traceable` line
- Return `usage_metadata` in the exact structure LangSmith expects

**Test**: Code review during Code and Test Run stage.

### G3: Don't Change Given Files
Only `gemini_client.py` changes, and only the body of `call_gemini()`. The locked test file, handler, server, and UI all stay as they are.

**How enforced**: 
- Execution plan lists only `gemini_client.py` as changing
- Checklist verifies no changes to given files

**Test**: Code review during Execution Plan and Code and Test Run stages.

## Success Criteria
1. All tests in `tests/test_module1.py` pass (the live test is skipped unless `RUN_LIVE=1`)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts above zero
3. `uv run check.py` passes every check
