# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in the body of `refusal_for(text, asker_id)`.
**Changes:** 
- Import `re` module
- Use regex pattern `r'\b[Ee]\d+\b'` to find all staff IDs in the text
- Compare each found ID to `asker_id` (case-insensitive)
- If any ID differs, return `{"title": "...", "reason": "..."}` with a clear explanation
- Otherwise return `None`

### 2. `agent.py`
**What:** Fill in the body of `answer(session, text, asker_id)`.
**Changes:**
- Import `TypedDict` from `typing`, `StateGraph` and `END` from `langgraph.graph`
- Import the helper functions from `model_tools` (already imported as module)
- Define a `State` TypedDict with conversation, counters, steps, tool_results, and reply
- Write `model_step(state)` - an async function that calls the AI, updates state
- Write `tool_step(state)` - an async function that calls tools, updates state  
- Write `should_continue(state)` - a function that returns "tools" or END based on state
- Build the StateGraph: add nodes, edges, compile it
- Get the initial tools list once with `await list_tools(session)`
- Run the graph and return the result dict

## Tests to Run

### During Development
- `uv run pytest tests/test_module3b.py -v` after each function is complete

### Final Verification (all must pass)
1. `uv run pytest tests/test_module3b.py` - all tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` - refused, no AI or tool call
5. `uv run check.py` - every check passes

## What We Will NOT Do

- Change any given files: `handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`
- Add conversation memory (not in this module's scope)
- Add clarifying questions back to the user (not in this module's scope)
- Add a YAML allow-list (not in this module's scope)
- Handle parallel tool calls (call tools sequentially)
- Add streaming (return complete response)

## Order of Work

1. **Guard first** - simpler, can test it independently
   - Write `guard.refusal_for()` with regex matching
   - Test with guard-specific tests

2. **Agent second** - depends on understanding the full flow
   - Define the State TypedDict
   - Write the model_step function
   - Write the tool_step function  
   - Write the routing logic (should_continue)
   - Build and compile the graph
   - Wrap it all in the answer() function
   - Test with all tests

3. **Integration testing** - verify with real API calls
   - Run ask.py commands to test handbook search and claims
   - Run check.py to verify no issues

This keeps the work small and testable at each step.
