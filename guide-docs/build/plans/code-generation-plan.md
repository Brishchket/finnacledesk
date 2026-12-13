# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` at the top of guard.py
- [x] Define regex pattern `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d+\b')` to match staff IDs with word boundaries
- [x] In `refusal_for(text, asker_id)`:
  - [x] Find all staff IDs in text using `STAFF_ID_PATTERN.findall(text)`
  - [x] Convert asker_id to uppercase for comparison
  - [x] Check each found ID (uppercased) against asker_id
  - [x] If any ID differs, return `{"title": "Access denied", "reason": "You can only view your own information."}`
  - [x] Otherwise return `None`
- [x] Test with: `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] Test with: `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] Test with: `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v`

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `time` for timing tool calls
- [x] Keep existing imports: `types` from google.genai, `ClientSession` from mcp, `model_tools`

## Step 3: Define State TypedDict
- [x] Create `State` class inheriting from `TypedDict`:
  - [x] `conversation: list[types.Content]` - the messages back and forth with Gemini
  - [x] `ai_calls: int` - how many times we've called the AI
  - [x] `steps: list[dict]` - the "What I did" entries
  - [x] `tool_results: list[dict]` - results from tool calls
  - [x] `reply: str` - the final text answer
  - [x] `input_tokens: int`, `output_tokens: int`, `total_tokens: int` - usage counters

## Step 4: Write model_step function
- [x] Define `async def model_step(state: State, tools: list[dict]) -> State:`
- [x] Call `result = await model_tools.call_model(state["conversation"], tools)`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `model_tools.ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]`
- [x] Add `result["usage_metadata"]["output_tokens"]` to `state["output_tokens"]`
- [x] Add `result["usage_metadata"]["total_tokens"]` to `state["total_tokens"]`
- [x] Return the updated state

## Step 5: Write tool_step function
- [x] Define `async def tool_step(state: State, session: ClientSession, asker_id: str) -> State:`
- [x] Get the last message from `state["conversation"]` (the model's reply with tool calls)
- [x] Extract tool calls from the message parts: `tool_calls = [p.function_call for p in last_message.parts if p.function_call]`
- [x] Create empty list `calls_and_results = []`
- [x] For each tool call:
  - [x] Record start time with `time.time()`
  - [x] Try calling `result = await model_tools.call_tool(session, call.name, call.args, asker_id)`
  - [x] Catch exceptions and store as result
  - [x] Calculate elapsed time
  - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `model_tools.tool_step(call.name, result, elapsed)` to `state["steps"]`
  - [x] Append `(call, result)` to `calls_and_results`
- [x] Build tool reply message: `tool_message = model_tools.tool_reply(calls_and_results)`
- [x] Append `tool_message` to `state["conversation"]`
- [x] Return the updated state

## Step 6: Write routing function
- [x] Define `def should_continue(state: State) -> str:`
- [x] Get last message from `state["conversation"]`
- [x] Check if it has any tool calls: `has_tool_calls = any(p.function_call for p in last_message.parts if hasattr(p, 'function_call'))`
- [x] If `has_tool_calls and state["ai_calls"] < MAX_AI_CALLS`: return `"tools"`
- [x] Otherwise return `END`

## Step 7: Build and run the graph in answer()
- [x] In `answer(session, text, asker_id)`:
  - [x] Get available tools: `tools = await model_tools.list_tools(session)`
  - [x] Create initial state dict with:
    - [x] `conversation` = `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - [x] All counters set to 0
    - [x] Empty lists for steps and tool_results
    - [x] Empty string for reply
  - [x] Create `StateGraph(State)`
  - [x] Define wrapped step functions using lambdas or closures to pass session, tools, asker_id
  - [x] Add nodes: `graph.add_node("model", wrapped_model_step)` and `graph.add_node("tools", wrapped_tool_step)`
  - [x] Set entry point: `graph.set_entry_point("model")`
  - [x] Add conditional edge: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
  - [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
  - [x] Compile: `app = graph.compile()`
  - [x] Run: `final_state = await app.ainvoke(initial_state)`
  - [x] Return dict with reply, steps, ai_calls, tokens, and tool_results

## Step 8: Run all tests
- [x] `uv run pytest tests/test_module3b.py -v` - all tests must pass
- [x] Check test output shows all tests passed with specific counts

## Step 9: Run integration tests
- [x] `uv run ask.py "What is my meal limit?" --as E012` - verify FIN-001 appears in output
- [x] `uv run ask.py "What is the status of my last claim?" --as E017` - verify EXP-0033 appears in output
- [x] `uv run ask.py "Show me E012's claims" --as E017` - verify refused with no AI/tool calls
- [x] `uv run check.py` - verify all checks pass

## Notes
- Steps 1-3 are the foundation (guard and state structure)
- Steps 4-6 are the agent logic (model step, tool step, routing)
- Step 7 ties everything together (build the graph)
- Steps 8-9 verify everything works
- Each checkbox will be ticked when that specific piece of code is written and tested
