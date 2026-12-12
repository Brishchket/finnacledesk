# Test Report - Module 2: RAG over the Handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✓ All tests passed

**Output:**
```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\anike\Desktop\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.92s =========================
```

**Analysis:** All 6 unit tests passed. The 7th test (`test_live_the_meal_question_finds_fin_001`) was skipped because it's marked as a live test requiring `RUN_LIVE=1`.

---

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✓ Success

**Final output line:**
```
INFO -   - Rules indexed: 12
```

**Analysis:** The handbook was successfully downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB at `chroma_data/`.

---

## Integration Test 1: Real Question (FIN-001)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ Success

**Key findings:**
- Reply mentions FIN-001 and HR-017
- Citations list contains exactly 1 entry: FIN-001 with score 0.71
- Confidence level: "verified" (score >= 0.7)
- Search found 5 passages, best match score 0.71

**Citation JSON:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

**Analysis:** The system correctly found FIN-001 as the most relevant rule, and only rules mentioned in the reply that were actually found appear in citations.

---

## Integration Test 2: Made-up Rule (FIN-099)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✓ Success

**Key findings:**
- Reply: "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team."
- No "citations" field in the response (or it would be empty)
- Confidence level: "unsure" with note "The answer cites no handbook rule."

**Analysis:** The system correctly prevented FIN-099 (a made-up rule) from appearing as a citation. The `found_rule_ids()` filter worked as designed.

---

## Full System Validation

**Command:** `uv run check.py`

**Result:** ✓ All 8 checks passed

**Output:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
1. All .env settings have values - PASS
2. GET / returns the chat page - PASS
3. GET /api/employees returns staff list - PASS
4. POST /api/chat returns reply, steps, usage - PASS
5. Gemini answers test question - PASS
6. LangSmith tracing is configured - PASS
7. handle() returns a reply - PASS
8. Handbook Index (Module 2) - PASS

---

## Summary

All success criteria met:

1. ✓ `uv run pytest tests/test_module2.py` - 6 passed, 1 skipped
2. ✓ `uv run build_index.py` - ended with "Rules indexed: 12"
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` - cited FIN-001 only
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
5. ✓ `uv run check.py` - all 8 checks passed

**Implementation complete:** The three functions (`split_into_rules()`, `search()`, and `found_rule_ids()`) work correctly together to enable retrieval-augmented generation with verified citations.
