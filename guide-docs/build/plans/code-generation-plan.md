# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in build_index.py
- [x] Import `re` at the top (already present)
- [x] Use `re.finditer(RULE_ID_PATTERN, text)` to find all rule headings
- [x] Convert iterator to list to access matches by index
- [x] Loop through matches with enumeration to get current and next positions
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Extract text from end of current heading to start of next heading (or end of file for last rule)
- [x] Strip whitespace from extracted text
- [x] Build dict with rule_id, title, text, and full_content
- [x] Return list of rule dicts

**Why this approach:** Using `finditer()` gives us match positions, so we can slice the text between headings precisely. Converting to a list lets us look ahead to find where each rule ends.

---

### Step 2: Implement `search()` in handbook_search.py
- [x] Call `embed_question(question)` to get query vector
- [x] Call `open_collection()` to get ChromaDB collection
- [x] Query collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract `distances` and `metadatas` from query result (ChromaDB returns nested lists)
- [x] Handle the nested structure: `distances[0]` and `metadatas[0]` are the actual lists
- [x] Loop through results using `zip(distances[0], metadatas[0])`
- [x] For each result, compute `score = max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict: spread metadata fields and add score
- [x] Return list of passages

**Why this approach:** ChromaDB's query returns nested lists (batch structure). We need to unwrap the first level. The score clamping ensures we meet the [0, 1] requirement even with floating-point edge cases.

---

### Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Build set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply text
- [x] Create empty result list
- [x] Create set to track already-seen IDs
- [x] Loop through extracted IDs in order
- [x] For each ID: if it's in found_ids AND not in seen set, add to result and mark as seen
- [x] Return result list

**Why this approach:** Using a set for found_ids gives O(1) lookup. Using a separate seen set ensures we return each ID only once at its first occurrence, while preserving reply order.

---

### Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all 7 tests pass (1 live test skipped)
- [x] Check test output for any warnings or errors

---

### Step 5: Build the handbook index
- [x] Execute `uv run build_index.py`
- [x] Verify it downloads or uses saved handbook
- [x] Verify it embeds 12 passages
- [x] Confirm final line says "Rules indexed: 12"

---

### Step 6: Test integration via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Check reply mentions FIN-001
- [x] Verify citations list includes FIN-001
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears

---

### Step 7: Run full validation
- [x] Execute `uv run check.py`
- [x] Verify all 8 checks pass
- [x] Confirm "Handbook Index (Module 2)" check passes

---

## Verification Points

**After Step 1:** `split_into_rules()` should pass:
- `test_the_handbook_splits_into_its_12_rules()`
- `test_each_rule_has_its_id_title_and_text()`

**After Step 2:** `search()` should pass:
- `test_the_closest_rule_comes_first()`
- `test_passages_are_best_first_with_all_their_fields()`

**After Step 3:** `found_rule_ids()` should pass:
- `test_only_rule_ids_the_search_found_are_kept()`
- `test_a_made_up_rule_is_never_shown_as_a_source()`

**After Steps 4-7:** All success criteria met, ready for Finish stage.
