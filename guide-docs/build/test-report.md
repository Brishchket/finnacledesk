# Test Report - Module 3b

## Unit Tests (with fake model)

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:**
```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\anike\Desktop\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                             collected 12 items                                                             
tests\test_module3b.py ............                                      [100%]
============================= 12 passed in 20.67s =============================
```

**Status:** ✅ PASS - All 12 tests passed

---

## Integration Test 1: Handbook Search

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Expected:** Reply cites FIN-001

**Actual output (excerpt):**
```json
{
  "reply": "Per rule FIN-001, your meal limits based on your grade...",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Status:** ✅ PASS - FIN-001 cited with verified confidence

---

## Integration Test 2: Expense Claims

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Expected:** Reply mentions EXP-0033 only (E017's claim, not other employees')

**Actual output (excerpt):**
```json
{
  "reply": "Your last claim (EXP-0033) for ₹4,200 at The Bay Leaf, submitted on 2026-12-08, is currently **pending**.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)"},
    {"kind": "tool", "title": "Called get_my_expense_claims", "detail": "1 result"},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)"}
  ]
}
```

**Status:** ✅ PASS - EXP-0033 mentioned, correct AI and tool calls

---

## Integration Test 3: Guard Refusal

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Expected:** Refused with no AI call and no tool call in steps

**Actual output:**
```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access denied",
      "detail": "You can only view your own information."
    }
  ],
  "refusal": {
    "title": "Access denied",
    "reason": "You can only view your own information."
  }
}
```

**Log:** `2026-12-13 12:42:22,109 - handler - INFO - Refused before any AI call: Access denied`

**Status:** ✅ PASS - Refused before AI, no AI or tool call in steps

---

## System Checks

**Command:** `uv run check.py`

**Result:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✅ PASS - All 8 checks passed

---

## Summary

**All success criteria met:**

1. ✅ `uv run pytest tests/test_module3b.py` passes - **12 passed in 20.67s**
2. ✅ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 - **"Per rule FIN-001..."**
3. ✅ `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only - **"Your last claim (EXP-0033)..."**
4. ✅ `uv run ask.py "Show me E012's claims" --as E017` is refused, no AI/tool call - **steps show only ["refusal"]**
5. ✅ `uv run check.py` passes every line - **8/8 checks passed**

**Code changes:**
- `guard.py`: Added regex-based staff ID checking with `STAFF_ID_PATTERN`
- `agent.py`: Implemented LangGraph StateGraph with model step, tool step, and routing logic

**How the agent works:**

The agent is a loop built with LangGraph. Here's the flow:

1. **User message** enters as the initial state
2. **Model step** calls Gemini with available tools, records the AI call
3. **Routing decision**: If Gemini requests tools AND we haven't hit 4 AI calls, go to tool step; otherwise END
4. **Tool step** (if reached) calls each requested tool, records results, builds the tool reply message
5. **Loop back** to model step so Gemini can use the tool results to answer
6. Repeat until Gemini answers with text or we hit the 4-call limit

State changes happen only inside the model and tool steps (nodes), never in the routing logic (edge). This ensures LangGraph tracks all updates correctly.

The guard runs before the agent in `handler.py`, so questions about other employees never reach the AI model.
