# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-wrapped inner function
- [x] Define an inner function that will be decorated with tenacity's `@retry`
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator
- [x] This function will handle the actual API call and can raise exceptions that trigger retries

**Why**: Tenacity's decorator automatically retries the function when it raises an exception. By wrapping just the API call, we can time the whole operation (including retries) from outside.

### Step 2: Implement the Gemini API call inside the retry-wrapped function
- [x] Create a Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object from generate_content

**Why**: This matches the required API structure from the rules. The client is created fresh for each call, and the config object properly passes the system instruction.

### Step 3: Extract reply text from the response
- [x] Get the text from the response using `response.text`
- [x] Handle cases where response.text might not exist by using `getattr(response, "text", "")`
- [x] This ensures we return an empty string if there's no text, as specified in the requirements

**Why**: The requirements say to return `""` if there is no text. Using `getattr` with a default is safer than accessing `.text` directly.

### Step 4: Extract token counts from the response
- [x] Read `response.usage_metadata.prompt_token_count` as `input_tokens`
- [x] Read `response.usage_metadata.candidates_token_count` as `output_tokens`
- [x] Read `response.usage_metadata.total_token_count` as `total_tokens`
- [x] Build the `usage_metadata` dict with keys: `input_tokens`, `output_tokens`, `total_tokens`

**Why**: These are the real token counts from Gemini that LangSmith needs for cost calculation. The key names must match what LangSmith expects.

### Step 5: Measure total duration including retries
- [x] Record start time before calling the retry-wrapped function: `start_time = time.time()`
- [x] Call the retry-wrapped function
- [x] Calculate duration after the call: `duration = time.time() - start_time`

**Why**: The requirements say duration must include all retries and waits. By timing from outside the retry wrapper, we capture everything.

### Step 6: Return the complete result dict
- [x] Build and return a dict with three keys:
  - `"reply"`: the extracted text (or empty string)
  - `"usage_metadata"`: the dict with token counts
  - `"duration"`: the total seconds as a float

**Why**: This is the exact structure the handler expects and that the tests verify.

### Step 7: Handle exhausted retries
- [x] Wrap the retry-wrapped function call in a try/except block
- [x] Catch any exception that makes it through all 3 retry attempts
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")` with a short, clear message

**Why**: After 3 failures, tenacity will let the exception through. We catch it and convert it to `GeminiAPIError` so the handler can show a friendly message to users.

## Verification After Implementation

After writing the code, verify:
1. The `@traceable` decorator line is unchanged above the function
2. The function signature and docstring are unchanged
3. Only the function body (the `raise NotImplementedError` line) was replaced
4. No API keys are printed or logged in the code
5. All imports needed (time, tenacity decorators, genai, types) are already present in the file
