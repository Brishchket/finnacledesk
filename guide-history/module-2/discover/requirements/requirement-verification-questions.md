# Requirement Verification Questions - Module 2

## Questions

### Q1: Rule text boundaries
When a rule's text runs from the end of its heading to the start of the next heading, should we include the newline after the heading but trim leading/trailing whitespace from the extracted text?

A. Include all whitespace exactly as written  
B. Trim leading and trailing whitespace only (preserves internal formatting)  
**C. Trim leading/trailing whitespace and normalize internal spacing (RECOMMENDED)**  
D. Other (please describe)

**Reason:** The task says "with spaces trimmed" and tests check that FIN-003 is not in FIN-001's text. Option B is safest and matches the test expectations.

[Answer]:Trim leading/trailing whitespace and normalize internal spacing

---

### Q2: Score boundary handling
When converting Chroma's cosine distance to a score (1 - distance), should we clamp negative scores to 0.0?

A. Allow negative scores if distance > 1.0  
**B. Clamp to [0.0, 1.0] range (RECOMMENDED)**  
C. Raise an error if distance is outside [0.0, 1.0]  
D. Other (please describe)

**Reason:** The task explicitly states "score from 0 to 1" and "kept between 0 and 1". Option B ensures we meet this requirement even with floating-point edge cases.

[Answer]:. Clamp to [0.0, 1.0] range

---

### Q3: Rule ID matching order
When extracting rule IDs from the reply, should we preserve the first occurrence of each ID or return duplicates if the reply mentions the same ID multiple times?

A. Return each ID every time it appears (allow duplicates)  
**B. Return each ID only once, at its first occurrence (RECOMMENDED)**  
C. Return each ID only once, sorted alphabetically  
D. Other (please describe)

**Reason:** The task says "in the order the reply first names them", which implies first occurrence only. The test checks that FIN-001 appears once even though it appears twice in the reply.

[Answer]:Return each ID only once, at its first occurrence

---

### Q4: Empty handbook section handling
If the handbook text between two rule headings is empty or contains only whitespace, should we still create a rule entry with empty text?

A. Create the rule with empty text field  
**B. Skip rules with empty text (RECOMMENDED)**  
C. Raise an error  
D. Other (please describe)

**Reason:** The handbook has 12 rules per the test. If all 12 have content, this is not an issue. But it's good practice to skip malformed entries rather than index empty passages.

[Answer]:Skip rules with empty text

---

### Q5: Chroma query result handling
When Chroma returns fewer than TOP_K results (edge case with small index), should we return all available results or pad with empty entries?

A. Pad with None or empty dict entries to reach TOP_K  
**B. Return only the actual results found (RECOMMENDED)**  
C. Raise an error if less than TOP_K found  
D. Other (please describe)

**Reason:** The test says "len(passages) <= handbook_search.TOP_K", confirming we return at most TOP_K, not exactly TOP_K. This is standard for search systems.

[Answer]:Return only the actual results found

---

### Q6: Case sensitivity for rule ID matching
When finding rule IDs in the reply text, should matching be case-sensitive?

**A. Case-sensitive (FIN-001 matches, fin-001 does not) (RECOMMENDED)**  
B. Case-insensitive (FIN-001 and fin-001 both match)  
C. Normalize to uppercase before matching  
D. Other (please describe)

**Reason:** The RULE_ID pattern is `\b[A-Z]+-\d{3}\b` which explicitly requires uppercase. The handbook uses uppercase consistently (FIN-001, AUTO-001, etc.).

[Answer]:Case-sensitive (FIN-001 matches, fin-001 does not)

---

## Assumptions

1. **Handbook format is stable:** Rule headings follow the pattern `### **FIN-001 Title**` or the cleaned version `### FIN-001 Title`. The RULE_ID_PATTERN in build_index.py handles both.

2. **One rule per heading:** Each heading that matches RULE_ID_PATTERN starts exactly one rule. No nested rules.

3. **Chroma collection exists before search:** The search() function assumes the index was built. If not, open_collection() will raise FileNotFoundError with a helpful message (already in the given code).

4. **TOP_K is sufficient:** With 12 rules total and TOP_K=5, we return enough context for most questions.

5. **Score precision:** Rounding scores to 2 decimal places (as handler.py does) is acceptable. We'll keep full precision in search() and let the handler round for display.

6. **Embedding consistency:** Questions and documents use the same embedding model (gemini-embedding-2) with appropriate task types (RETRIEVAL_QUERY vs RETRIEVAL_DOCUMENT), ensuring meaningful cosine similarity.
