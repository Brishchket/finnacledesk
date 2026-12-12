# Requirements - Module 2: RAG over the Handbook

## Goal
Enable FinnacleDesk to answer questions using the company's Finance handbook instead of Gemini's general knowledge. The system must cite only real handbook rules, never invented ones, so the Finance team can verify every answer.

## Functional Requirements

### FR1: Split handbook into searchable passages
**What:** Parse the Finance handbook markdown into 12 separate rule passages, one per rule heading.

**How:** Each rule starts with a heading like `### FIN-001 Meals`. Extract the rule ID (FIN-001), title (Meals), and text (everything from after the heading until the next heading or end of file). Trim leading and trailing whitespace from the text.

**Output:** A list of dicts, each with:
- `rule_id`: string like "FIN-001"
- `title`: string like "Meals"
- `text`: the rule's content paragraph(s)
- `full_content`: formatted as "{rule_id} {title}\n\n{text}" (this is what gets embedded)

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003", confirming proper text boundaries.

---

### FR2: Search handbook by semantic similarity
**What:** Given a question, find the TOP_K (5) most relevant handbook passages using vector similarity.

**How:** 
1. Convert the question to an embedding vector using `embed_question()` (Gemini with task type RETRIEVAL_QUERY)
2. Query the ChromaDB collection (opened via `open_collection()`) for the 5 nearest neighbors using cosine distance
3. Convert each result's cosine distance to a score: `score = 1 - distance`, clamped to [0.0, 1.0]
4. Return passages in best-first order, each including the metadata (rule_id, title, text, source) plus the score

**Output:** List of up to 5 dicts, each with `rule_id`, `title`, `text`, `source`, and `score` (float from 0 to 1, where 1 is most similar).

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points at FIN-003, which comes first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending score order and all required fields.

---

### FR3: Filter citations to actually-found rules
**What:** Extract rule IDs mentioned in Gemini's reply, keeping only those that the search actually found.

**How:**
1. Use the RULE_ID regex pattern (`\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply text (case-sensitive)
2. Build a set of rule IDs from the passages the search returned
3. Keep only IDs that appear in both, preserving the order of first occurrence in the reply
4. Remove duplicates (each ID appears at most once, at its first mention)

**Output:** List of rule ID strings in the order the reply first mentions them.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies that reply mentions "FIN-099 and FIN-001" but only FIN-001 (which was found) is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms the full integration: handler receives passages for FIN-001 and FIN-011, reply mentions "FIN-001" and "FIN-099", only FIN-001 appears in citations.

---

## Guardrails

### G1: Never cite invented rules
**Risk:** Gemini can hallucinate rule IDs (like FIN-099). If shown as sources, users will trust false information.

**Enforcement:** `found_rule_ids()` acts as a whitelist filter. It compares rule IDs in the reply against the list of passages the search actually returned. Only IDs present in both lists are returned. This is pure Python string matching—no AI involved, so no possibility of the filter itself hallucinating.

**Verification:** Test with `uv run ask.py "What does rule FIN-099 say?" --as E012` and confirm no citation for FIN-099 appears in the output.

---

### G2: Preserve text boundaries between rules
**Risk:** If one rule's text includes the next rule's heading, search results become confusing and may mix unrelated rules.

**Enforcement:** The regex `RULE_ID_PATTERN` finds all rule headings. We iterate through matches and slice text from the end of one heading to the start of the next. The last rule gets text from its heading to the end of the file.

**Verification:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains its own content ("2,500") but does not contain "FIN-003" (the next rule's ID).

---

### G3: Keep scores in valid range
**Risk:** Floating-point arithmetic or unexpected distance values from ChromaDB could produce scores outside [0, 1], breaking confidence calculations in the handler.

**Enforcement:** After computing `score = 1 - distance`, clamp it: `max(0.0, min(1.0, score))`. This handles edge cases like negative distances or distances slightly over 1.0 due to numerical precision.

**Verification:** Test suite checks `all(0.0 <= s <= 1.0 for s in scores)` in `test_passages_are_best_first_with_all_their_fields()`.

---

## Testing Strategy

**Unit tests (no API key needed):**
- Use saved handbook file (`handbook/finance-policy.md`)
- Use fake embedder that returns fixed vectors (defined in test fixtures)
- Use ephemeral ChromaDB collection created on-the-fly
- Run with: `uv run pytest tests/test_module2.py`

**Integration tests:**
- `uv run build_index.py` must end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no FIN-099 citation
- `uv run check.py` must pass all checks (including handbook index exists)

**Live test (requires API key):**
- `test_live_the_meal_question_finds_fin_001()` runs only when RUN_LIVE=1 is set
- Uses real Gemini embeddings and the actual index
- Verifies FIN-001 appears in top 3 results for meal question

---

## Out of Scope

- Changing the embedding model or distance metric (given as cosine)
- Modifying the download, cleaning, or embedding process (given code)
- Changing handler.py, main.py, or the UI (Module 1 code remains untouched except for the calls to our three functions)
- Multi-modal search (text only for now)
- Re-ranking search results (best-first by cosine similarity only)
