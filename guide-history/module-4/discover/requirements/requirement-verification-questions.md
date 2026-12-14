# Requirements Verification Questions: Module 4

## Question 1: Duplicate detection scope
When checking for duplicates (FIN-008), should the comparison look only at this employee's earlier claims, or across all employees in the system?

**A.** Only this employee's earlier claims (what `earlier_claims` contains)  
**B.** All claims across all employees  
**C.** This employee plus their team  
**D.** Other (please describe)

**Recommended:** A — The function receives `earlier_claims` for this employee only, and the tests show duplicate checks within one employee's history.

[Answer]: A  Only this employee's earlier claims (what `earlier_claims` contains)

---

## Question 2: Vendor normalization details
The rules say to compare vendors "ignoring capitals and extra spaces". Should we also handle other variations?

**A.** Only lowercase conversion and collapsing multiple spaces to one  
**B.** Also trim leading/trailing spaces  
**C.** Also remove punctuation like periods and commas  
**D.** Other (please describe)

**Recommended:** B — Trim and normalize spaces, but keep punctuation since "Cafe Aroma" and "Cafe, Aroma" are different vendors.

[Answer]: AAlso trim leading/trailing spaces

---

## Question 3: Date comparison boundary
FIN-003 says "at most max_age_days old" (30 days passes, 31 fails). Is this calendar days from today back to the expense date?

**A.** Yes, calendar days: today minus expense_date, then compare to max_age_days  
**B.** Business days only  
**C.** Days as of end of business today  
**D.** Other (please describe)

**Recommended:** A — The test shows expense_date="2026-11-09" with today=2026-12-09 passes (exactly 30 days), and "2026-11-08" fails (31 days).

[Answer]: AYes, calendar days: today minus expense_date, then compare to max_age_days

---

## Question 4: Multiple rule failures
If a claim fails more than one rule (for example it's both a duplicate and over the deadline), which `decided_by` should be returned?

**A.** The first rule that failed in order (FIN-008 over FIN-003)  
**B.** The most serious failure  
**C.** List all failed rules  
**D.** Other (please describe)

**Recommended:** A — The docstring says "refused...if a duplicate, else...if past the deadline", showing priority order. The test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 takes precedence.

[Answer]: A.List all failed rules

---

## Question 5: Unknown grade handling
If the employee's grade is empty string or not in the meal_limit dictionary, what should happen?

**A.** Return "manager_review" with decided_by ""  
**B.** Refuse the claim  
**C.** Use a default limit  
**D.** Other (please describe)

**Recommended:** A — The docstring says "anything not clearly fine...goes to a person, never to approval." The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]: ARefuse the claim

---

## Question 6: Check result details
Each check must record what was compared. How specific should the "checked" field be?

**A.** Just the values: "2600 against 2500"  
**B.** Values with units: "₹2,600 against limit ₹2,500"  
**C.** Plain description of what was compared, with the actual values  
**D.** Other (please describe)

**Recommended:** C — The test `test_each_check_says_what_was_compared` only requires that `check["checked"]` exists and is truthy. Plain text like "amount 2600 against meal limit 2500 for grade 3" is clear for someone reviewing the decision.

[Answer]: A Plain description of what was compared, with the actual values

---

## Assumptions

1. **Date format:** The expense_date in the claim dict is a string in "YYYY-MM-DD" format, which we parse to datetime.date for comparison.

2. **Amount precision:** The amount is a number (int or float) in rupees, and we compare it directly to the limit without rounding.

3. **Rule order matters:** We check all three rules but stop at the first refusal for `decided_by`.

4. **Empty earlier_claims:** If earlier_claims is an empty list, there are no duplicates, so FIN-008 passes.

5. **Checks always present:** The returned dict includes all three checks, showing what was compared and whether each passed, even if an earlier rule already refused the claim.
