# Requirements - Module 3b: The Guard and The Agent

## Goal
Add two privacy and cost guardrails to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that uses LangGraph to let the AI model decide which tools to call, stopping after at most 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Refuse questions about other employees
**What:** The guard checks if a message mentions any staff ID other than the asker's own ID, and refuses it before any AI or tool call happens.

**How:** `guard.refusal_for(text, asker_id)` searches the message text for staff IDs matching the pattern `E` followed by digits (like E012, e017), case-insensitive, with word boundaries (`\b[Ee]\d+\b`). If any found ID differs from `asker_id` (case-insensitive comparison), return a dict with `{"title": "...", "reason": "..."}` explaining the refusal in plain words. If no IDs are found, or all found IDs match the asker's, return `None`.

**Output:** Either `None` (message may proceed) or a dict with two string fields: `title` (short, like "Access denied") and `reason` (a sentence explaining why).

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own ID return None. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the full flow: refusal step appears, AI call count is 0.

---

### FR2: Build an agent loop with LangGraph
**What:** `agent.answer(session, text, asker_id)` creates a LangGraph `StateGraph` with three components: a model step (node), a tool step (node), and a routing edge that decides whether to call tools, loop back to the model, or end.

**How:** 
1. Define a `TypedDict` state with fields: `conversation` (list of `types.Content`), `ai_calls` (int), `steps` (list of dicts), `tool_results` (list of dicts), `reply` (str), `input_tokens`, `output_tokens`, `total_tokens` (all ints).
2. Initialize state with the user's message: `conversation` starts with `[types.Content(role="user", parts=[types.Part(text=text)])]`, counters at 0.
3. Build a `StateGraph` with two nodes: `"model"` and `"tools"`.
4. Set `"model"` as the entry point.
5. Add a conditional edge from `"model"` that routes to `"tools"` if the model requested tools AND `ai_calls < MAX_AI_CALLS`, otherwise to `END`.
6. Add an edge from `"tools"` back to `"model"`.

**Output:** The compiled graph, invoked with the initial state, returns the final state dict.

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies the agent calls the tool, gets the data, and answers. `test_the_steps_are_in_the_order_they_happened` checks step order is ["ai", "tool", "ai"].

---

### FR3: Model step - call AI and update state
**What:** The model step calls Gemini with the current conversation and available tools, appends Gemini's reply to the conversation, increments `ai_calls`, adds an AI step, extracts the reply text, and updates token counters.

**How:**
1. Get tools with `await model_tools.list_tools(session)` (once, can be done outside the step and passed in via closure).
2. Call `await model_tools.call_model(state["conversation"], tools)`.
3. Append the returned `content` to `state["conversation"]`.
4. Increment `state["ai_calls"]` by 1.
5. Append `model_tools.ai_step(state["ai_calls"], result)` to `state["steps"]`.
6. If `result["text"]` is not empty, set `state["reply"] = result["text"]`.
7. Add `result["usage_metadata"]` tokens to the state's token counters.

**Output:** Returns the updated state dict (LangGraph passes it to the next step or edge).

**Test:** `test_the_agent_calls_the_tool_then_answers` checks `ai_calls == 2` and `reply` is set. `test_the_tokens_are_added_up` verifies token sums across multiple calls.

---

### FR4: Tool step - call requested tools and update state
**What:** The tool step calls each tool the model requested, records the results (or errors), builds a tool reply message for Gemini, and appends it to the conversation.

**How:**
1. Get the last message in `state["conversation"]` (the model's reply with tool calls).
2. For each tool call in that message's parts:
   - Call `await model_tools.call_tool(session, call.name, call.args, asker_id)`, wrapped in try/except to catch errors.
   - Append `{"name": call.name, "data": result_or_error}` to `state["tool_results"]`.
   - Append `model_tools.tool_step(call.name, result_or_error, seconds)` to `state["steps"]`.
3. Build a list of `(call, result_or_error)` tuples and pass to `model_tools.tool_reply(calls_and_results)` to get the message for Gemini.
4. Append that message to `state["conversation"]`.

**Output:** Returns the updated state dict.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks `tool_results` contains claims data. `test_the_steps_are_in_the_order_they_happened` verifies the tool step appears between AI steps.

---

### FR5: Stop after 4 AI calls
**What:** The agent must not make more than `MAX_AI_CALLS` (4) calls to Gemini in one message, even if the model keeps asking for tools.

**How:** The conditional edge checks `state["ai_calls"] < MAX_AI_CALLS` before routing to the tool step. If the limit is reached, the edge routes to `END` instead, stopping the loop.

**Output:** If stopped at the limit without a reply, `state["reply"]` remains `""`, and `handler.py` shows its fallback message.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that always asks for tools and verifies `ai_calls <= 4`.

---

### FR6: Return the agent's result
**What:** `agent.answer()` returns a dict with the final reply, steps, usage, and tool results for `handler.py` to process.

**How:** After the graph finishes, extract from the final state and return:
```python
{
    "reply": state["reply"],
    "steps": state["steps"],
    "ai_calls": state["ai_calls"],
    "input_tokens": state["input_tokens"],
    "output_tokens": state["output_tokens"],
    "total_tokens": state["total_tokens"],
    "tool_results": state["tool_results"],
}
```

**Output:** A dict matching the structure `handler.py` expects.

**Test:** All tests check the returned dict structure. `test_two_messages_in_a_row_through_the_chat_page` verifies the full integration with the HTTP route.

---

## Guardrails

### G1: Privacy - refuse questions about others before AI sees them
**Risk:** An employee asks "What did E012 claim?" and the AI might answer if it has access to the tool. Even if the tool filters by asker, the question itself reveals interest in another employee's data.

**Enforcement:** `guard.refusal_for()` runs before `agent.answer()` in `handler.py`. It uses a regex to find staff IDs in the text. This is pure Python string matching—no AI involved, so no prompt injection can bypass it. If any found ID doesn't match the asker's (case-insensitive), the guard returns a refusal dict, and `handler.py` returns immediately with a refusal step, never calling the agent.

**Verification:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms `model.calls == 0` and steps show only `["refusal"]`. Manual test: `uv run ask.py "Show me E012's claims" --as E017` shows no AI call or tool call in the output.

---

### G2: Cost control - stop after 4 AI calls
**Risk:** A confused or adversarial prompt could cause the model to loop, requesting tools repeatedly without ever answering, running up API costs.

**Enforcement:** `MAX_AI_CALLS = 4` is a constant. The model step increments `state["ai_calls"]` after every call. The conditional edge checks this counter and routes to `END` if it reaches the limit, breaking the loop. This is enforced in the graph structure, not in a prompt, so the model cannot override it.

**Verification:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times and verifies `model.calls <= 4`. The state's `ai_calls` also stays at 4 or below.

---

### G3: State changes only in nodes, not edges
**Risk:** LangGraph ignores state modifications made in edge functions (the routing logic), which would leave `reply` empty or drop steps.

**Enforcement:** All state updates (appending to `conversation`, `steps`, `tool_results`, incrementing counters, setting `reply`) happen inside the model and tool step functions. The conditional edge only reads state to decide routing; it returns a string (`"tools"` or `END`) without modifying state.

**Verification:** `test_the_agent_calls_the_tool_then_answers` checks that `result["reply"]` is not empty, confirming state changes in the model step are preserved. Code review during the Code Generation Plan stage.

---

## Testing Strategy

**Unit tests (no API key needed, using fake model):**
- `tests/test_module3b.py` provides a `FakeModel` that asks for `get_my_expense_claims` a configurable number of times, then answers with a fixed string.
- Tests verify: guard refusal logic, agent loop flow, step ordering, token accumulation, 4-call limit.
- Run with: `uv run pytest tests/test_module3b.py`

**Integration tests (require Gemini API key and MCP server):**
- `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001 (search_handbook tool works).
- `uv run ask.py "What is the status of my last claim?" --as E017` must mention EXP-0033 only (get_my_expense_claims tool works).
- `uv run ask.py "Show me E012's claims" --as E017` must be refused with no AI or tool call in steps.
- `uv run check.py` must pass all checks.

**HTTP route test:**
- `test_two_messages_in_a_row_through_the_chat_page` sends two POST requests to `/api/chat` and verifies each gets a fresh MCP connection and completes successfully.

---

## Out of Scope

- Conversation memory across messages (each message starts fresh; mentioned as "in the full build only").
- Asking clarifying questions back to the user (not in this module).
- A YAML allow-list of safe queries (not in this module).
- Parallel tool calls (call tools sequentially as the model requests them).
- Streaming responses (the agent returns the complete reply after all steps finish).
- Modifying the given files: `handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py` all stay unchanged.
