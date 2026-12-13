# Execution Plan - Module 2: RAG over the Handbook

## Overview
Implement three functions to enable retrieval-augmented generation (RAG). Each function is small and focused, testable independently using the locked test file.

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()`
**Location:** Line 59 (replace the `raise NotImplementedError`)

**What:** Parse cleaned markdown text into 12 rule dicts

**How:**
1. Use `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule headings
2. For each match, extract rule_id (group 1) and title (group 2)
3. Find the text between this heading and the next heading (or end of file)
4. Strip leading/trailing whitespace from the text
5. Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
6. Return list of dicts with keys: rule_id, title, text, full_content

**Lines changed:** ~15 lines of code

---

### 2. `handbook_search.py` - Add `search()`
**Location:** Line 62 (replace the `raise NotImplementedError`)

**What:** Find the TOP_K most similar passages to a question

**How:**
1. Call `embed_question(question)` to get the query vector
2. Call `open_collection()` to get the ChromaDB collection
3. Query the collection: `collection.query(query_embeddings=[vector], n_results=TOP_K)`
4. Extract distances and metadatas from the result
5. For each result, compute `score = max(0.0, min(1.0, 1.0 - distance))`
6. Build passage dict with metadata fields (rule_id, title, text, source) plus score
7. Return list of passages (already in best-first order from ChromaDB)

**Lines changed:** ~15 lines of code

---

### 3. `handbook_search.py` - Add `found_rule_ids()`
**Location:** Line 74 (replace the `raise NotImplementedError`)

**What:** Filter reply's rule IDs to only those the search found

**How:**
1. Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
2. Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
3. Use a list to track seen IDs and preserve first-occurrence order
4. For each ID in the reply, if it's in the passages set and not yet seen, add it to the result
5. Return the filtered list

**Lines changed:** ~8 lines of code

---

## Tests to Run

### Unit tests (no key needed)
```bash
uv run pytest tests/test_module2.py
```
Expected: All 7 tests pass (the 8th test marked `@pytest.mark.live` is skipped)

### Build the index
```bash
uv run build_index.py
```
Expected: Downloads handbook (or uses saved copy), embeds 12 rules, ends with "Rules indexed: 12"

### Integration test via CLI
```bash
uv run ask.py "What is my meal limit?" --as E012
```
Expected: Reply mentions FIN-001, citations list includes FIN-001 (and possibly other rules the reply mentions)

```bash
uv run ask.py "What does rule FIN-099 say?" --as E012
```
Expected: No citation for FIN-099 (made-up rule)

### Full validation
```bash
uv run check.py
```
Expected: All 8 checks pass (including "Handbook Index (Module 2)")

---

## What We Will NOT Do

- Change any given helpers (`download_handbook`, `clean_markdown`, `embed_passages`, `build_index` in build_index.py)
- Modify `open_collection()` or `embed_question()` in handbook_search.py
- Touch handler.py (it already calls our functions correctly)
- Change tests/test_module2.py (locked file)
- Modify main.py, gemini_client.py, or any UI files
- Change the ChromaDB version (stays at 1.5.9 as pinned)
- Add new dependencies beyond what's already in the project

---

## Work Sequence

1. Implement `split_into_rules()` in build_index.py
2. Implement `search()` in handbook_search.py
3. Implement `found_rule_ids()` in handbook_search.py
4. Run unit tests to verify correctness
5. Build the index with the real handbook
6. Test through CLI to verify integration
7. Run full validation with check.py

Total scope: ~40 lines of code across 3 functions in 2 files.
