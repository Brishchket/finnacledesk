# Requirement Verification Questions - Module 3b

## Q1: Staff ID Pattern Detection
When checking for staff IDs in messages, should the guard detect only standalone IDs or also IDs within words?

**A.** Match only standalone IDs like "Show me E012's claims" (word boundaries required)  
**B.** Also match IDs inside words like "checkE012status"  
**C.** Use a simple scan for the pattern anywhere in the text  
**D.** Other (please describe)

**Recommended:** A - Word boundaries prevent false positives and match how people naturally write IDs.

[Answer]: A A & B

---

## Q2: Multiple Staff IDs in One Message
If a message mentions multiple staff IDs (e.g., "Compare E012 and E014"), what should happen?

**A.** Refuse if ANY mentioned ID is not the asker's  
**B.** Refuse only if ALL mentioned IDs are different from the asker's  
**C.** Allow it if the asker's ID is mentioned among others  
**D.** Other (please describe)

**Recommended:** A - Any mention of another employee's ID should be refused to protect privacy.

[Answer]: ARefuse only if ALL mentioned IDs are different from the asker's

---

## Q3: Agent Loop Termination
When the agent reaches MAX_AI_CALLS (4) without getting a text reply, what should it return?

**A.** Return empty reply "" with the steps that happened  
**B.** Return a default message like "I couldn't complete that request"  
**C.** Raise an exception  
**D.** Other (please describe)

**Recommended:** A - The test expects "" when stopped at the limit, and handler.py has fallback logic.

[Answer]: A Return a default message like "I couldn't complete that request"

---

## Q4: Tool Call Error Handling
If a tool call fails (raises an exception), should the agent:

**A.** Pass the error back to the model so it can respond or try a different tool  
**B.** Stop immediately and return the error  
**C.** Skip the failed tool and continue with others if the model requested multiple  
**D.** Other (please describe)

**Recommended:** A - The model can explain the issue to the user or choose a different approach.

[Answer]: AThe model can explain the issue to the user or choose a different approach.


---

## Q5: State Structure
What fields should the agent's state TypedDict contain?

**A.** Minimal: conversation (list of Contents), ai_calls (int), steps (list), tool_results (list), reply (str), and token counters  
**B.** Add session and asker_id to state so they're available in every step  
**C.** Keep session and asker_id outside state, passed as separate parameters to each step function  
**D.** Other (please describe)

**Recommended:** A - State holds conversation and accumulators; session and asker_id can be in function closures since they don't change.

[Answer]: AState holds conversation and accumulators; session and asker_id can be in function closures since they don't change.

---

## Q6: LangGraph Routing Logic
The edge after the model step should route to:

**A.** Tool step if tool_calls exist AND ai_calls < MAX_AI_CALLS, otherwise END  
**B.** Tool step if tool_calls exist (no call limit check in the edge), with the model step itself checking the limit  
**C.** Tool step if tool_calls exist, with a separate node to check the limit  
**D.** Other (please describe)

**Recommended:** A - Clean separation: the edge checks both conditions, making the flow logic clear in one place.

[Answer]: AA - Clean separation: the edge checks both conditions, making the flow logic clear in one place.

---

## Assumptions

1. **Staff ID format**: IDs follow the pattern `E` followed by digits (like E012, E017), case-insensitive for matching but preserving the original in the refusal message.

2. **Tool list**: The agent calls `list_tools(session)` once at the start to get available tools for the model.

3. **Conversation initialization**: Start with one user message containing the employee's question text.

4. **Step ordering**: Steps are appended in chronological order as they happen (AI call, then tool calls, then next AI call, etc.).

5. **Token accumulation**: Sum input_tokens, output_tokens, and total_tokens across all AI calls; tool calls don't add tokens.

6. **LangGraph version**: Using 1.2.16 as pinned; the API for StateGraph, add_node, add_edge, and add_conditional_edges is stable in this version.
