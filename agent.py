"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """State for the agent graph - the conversation and accumulators."""
    conversation: list[types.Content]
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools once at the start
    tools = await model_tools.list_tools(session)
    
    # Define the model step - calls AI and updates state
    async def model_step(state: State) -> State:
        result = await model_tools.call_model(state["conversation"], tools)
        
        # Append Gemini's reply to the conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Add "What I did" step
        state["steps"].append(model_tools.ai_step(state["ai_calls"], result))
        
        # Update reply if the model gave text
        if result["text"]:
            state["reply"] = result["text"]
        
        # Accumulate token usage
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        return state
    
    # Define the tool step - calls tools and updates state
    async def tool_step(state: State) -> State:
        # Get the last message (model's reply with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [p.function_call for p in last_message.parts if hasattr(p, 'function_call') and p.function_call]
        
        calls_and_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await model_tools.call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                result = e
            elapsed = time.time() - start
            
            # Record the tool result
            state["tool_results"].append({"name": call.name, "data": result})
            
            # Add "What I did" step
            state["steps"].append(model_tools.tool_step(call.name, result, elapsed))
            
            # Save for building the tool reply message
            calls_and_results.append((call, result))
        
        # Build the tool reply message for Gemini
        tool_message = model_tools.tool_reply(calls_and_results)
        state["conversation"].append(tool_message)
        
        return state
    
    # Define the routing logic - decide where to go next
    def should_continue(state: State) -> str:
        last_message = state["conversation"][-1]
        has_tool_calls = any(hasattr(p, 'function_call') and p.function_call for p in last_message.parts)
        
        if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    
    # Initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    
    final_state = await app.ainvoke(initial_state)
    
    # Return the result dict handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
