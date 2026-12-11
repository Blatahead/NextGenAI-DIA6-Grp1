# TD3 report — Quantify and decide

**Session:** 11 December 2026 · **Course pack:** 2026-12-10-students-6 (kit of 07/12/2026) · **Data:** the TD 1 traces (`td1/traces-td1.csv`, `td1/reference-td1.csv`), the TD 2 vote and routing rule, and the data of the day as received at 13:30 (`td3/day-prices.csv`, `td3/traces-day-model.csv`, `td3/modified-case-en.md`). No new network call.

Pairs: **A** (Step 1, the costs) Benjamin and Antonin · **B** (Steps 2 and 5, the decision and the modified case) Jean-Walter and Noé · **C** (Steps 3 and 6, the analysis and the sources of slide 3) Emma and Bart.

**Replayed, derived and assumed material, stated once for the whole report:**
- The 20 lines of the day model `inclusionai/ling-3.0-flash-sante:free` are **replayed**: a run of 2026-09-25 supplied by the course, not a call made by us. Lines L3 and L5 use them.
- In the modified case, the HTTP 404 calls of `openai/gpt-oss-120b` are **derived** from our traces (one refused call per question sent to it), not observed.
- The cost of an error (E = 100 USD) and of an abstention (A = 12.50 USD) are **assumptions of the sub-group**.
- Every other figure is read in, or computed from, the real TD 1 traces.

Rebuild everything from the root of the repository (no key, no network):

```bash
python td3/build_table_td3.py    # Step 1: configuration table and cost of every call
python td3/decision_b.py         # Steps 2 and 5: outcomes check, costs per question, modified table
python td3/analysis_c.py         # Step 3: tipping points and intervals
python td3/review_a_check.py     # review A
python td3/review_b_check.py     # review B
python td3/review_c_check.py     # review C
```

## 1. Step 1 — The configuration table at the prices of the day (Pair A)

### 1.1 What we did
- **Inputs:** we copied the data of the day into `td3/` as received.
- **The table:** `td3/build_table_td3.py` builds **7 configurations**: the 6 required lines plus the optional 3-of-5 quorum.
  - It reuses our `vote_k_sur_n` (`kit/skeleton-multi-llm-en.py`) for the quorums.
  - It reuses our routing rule as code (`choose()` in `kit/atelier-routage.py`) for L6, so the written rule and the code give the same model on each question.
- **Outputs:**
  - [`td3/configuration-table-td3.csv`](../td3/configuration-table-td3.csv) uses the columns of the kit template of 07/12, plus `coverage`.
  - [`td3/cost-per-call-td3.csv`](../td3/cost-per-call-td3.csv) has one line per call (317 lines). Each line gives its trace lines, its tokens and its dated price.
- **The rules we applied:**
  - **Output tokens** are counted once: on Groq, `tokens_reasoning` is already inside `tokens_completion`.
  - **Refused calls** (HTTP 429) stay in attempts and access failures, and cost 0.
  - **Models with no paid route** of the exact same model get N/A, with their coverage and a known subtotal. This covers north-mini, dots and the day model.
  - **Real spend** is a separate column, with its proof for each model, and is never added to the API equivalent.
  - **Per-question costs** are divided by the 20 questions asked.

### 1.2 The table (prices of 2026-12-02)

| Line | Attempts | Access failures | Coverage | API equivalent (USD) | Per question (USD) | Right / wrong / no answer |
|---|---:|---:|---|---:|---:|---|
| L1 `gpt-oss-20b` alone | 22 | 2 | 20/20 | 0.00401546 | 0.000200773 | 18 / 2 / 0 |
| L2 `gpt-oss-120b` alone | 20 | 0 | 20/20 | 0.00754716 | 0.000377358 | 20 / 0 / 0 |
| L3 day model alone (replay) | 20 | 0 | 0/20 | N/A | N/A | 18 / 2 / 0 |
| L4 2-of-3 of TD 2 | 65 | 6 | 39/59 | N/A (known subtotal 0.02735676) | N/A | 14 / 2 / 4 |
| L5 2-of-3 of the day | 62 | 2 | 40/60 | N/A (known subtotal 0.01156262) | N/A | 20 / 0 / 0 |
| L6 routing rule of TD 2 | 21 | 1 | 20/20 | 0.00613688 | 0.000306844 | 20 / 0 / 0 |
| L7 3-of-5 (optional) | 107 | 8 | 59/99 | N/A (known subtotal 0.03137222) | N/A | 13 / 1 / 6 |

Real spend is 0 USD on every line: Groq Free plan and OpenRouter free routes, with the proofs in the column `actual_spend_evidence`.

### 1.3 One call by hand
The call is C01 on `openai/gpt-oss-120b` (`td1/traces-td1.csv`, lines 2–5): 638 input tokens and 101 output tokens, at 0.33 / 0.71 USD per million tokens (`td3/day-prices.csv` line 2, 2026-12-02).

(638 × 0.33 + 101 × 0.71) / 1,000,000 = **0.00028225 USD**

The full calculation is in [`td3/README.md`](../td3/README.md). With the kit prices of 2026-10-05, the same call gave 0.0001563 USD: a table built before the session would have been wrong.

### 1.4 What worked, what failed
- **What worked:**
  - The table was built within about 45 minutes of the data being published.
  - An independent recomputation of the totals per model gave the same values.
  - Pair C recomputed line L4 and found no discrepancy ([`review-C.md`](../td3/review-C.md)).
  - Pair B re-read the traces and confirmed every right, wrong and no-answer count ([`decision.md`](../td3/decision.md) §1).
- **What failed or was corrected:** the first version cited only the last physical line of each trace row. Because the SQL spans several lines, we changed it to cite the full range (for example "lines 2-5").
- _To complete if needed (pair A)._

## 2. Step 2 — The outcomes and the decision (Pair B)

_To fill (pair B), with links to [`td3/decision.md`](../td3/decision.md), [`td3/decision-b-output.txt`](../td3/decision-b-output.txt) and [`td3/slides-B.md`](../td3/slides-B.md):_
- the outcomes checked against A's table (no discrepancy);
- the use case, E and A, and where they come from;
- the total cost per question of the configurations, written as "x of 20";
- the recommendation (L6) and its check;
- the three slides;
- what worked and what failed.

## 3. Step 3 — The analysis (Pair C)

_To fill (pair C), with links to [`td3/analysis.md`](../td3/analysis.md):_
- the tipping point L1/L6 (E* = 0.00106071 USD) and L2/L6 (price factor 1.9175);
- the Wilson intervals (0 of 20 gives 0 % to 16.1 %; 2 of 20 gives 2.8 % to 30.1 %);
- the decision read again at the upper bound;
- the limits;
- what worked and what failed.

## 4. Step 4 — The cross-review

| Review | Reviewers | Recomputed | Found | Fixed |
|---|---|---|---|---|
| [`review-A.md`](../td3/review-A.md) | A (Benjamin, Antonin) | B's decision (7 lines, total per question) and the 7 lines of the modified table, with `td3/review_a_check.py` | No error of figure. Convention on the L2 subtotal in the modified case, `nature` label, placeholder in `analysis.md`, Step 5 done by B | Nothing in B's files. Placeholder passed to C |
| [`review-B.md`](../td3/review-B.md) | B (Jean-Walter, Noé) | C's tipping points and intervals, with `td3/review_b_check.py` | _to fill (pair B)_ | _to fill (pair B)_ |
| [`review-C.md`](../td3/review-C.md) | C (Emma, Bart) | A's line L4, with `td3/review_c_check.py` | _to fill (pair C)_ | _to fill (pair C)_ |

Commits: pair A before the review `c19ece690b645028ecac6ce4ad0dc317ccb8ae25`; review A `5944a7d2fc303f96d46bdfaacfd481f1dffcc3b4`. _Other pairs: to fill._

## 5. Step 5 — The modified case of the day: `gpt-oss-120b` withdrawn

_To fill (pair B), with links to [`td3/modified-case.md`](../td3/modified-case.md) and [`td3/modified-case-table.csv`](../td3/modified-case-table.csv):_
- the new table;
- the new decision (L6, 6.250076854 USD per question);
- the difference line by line;
- the cost of the withdrawal (6.24977 USD per question).

Pair A checked the 7 lines independently ([`review-A.md`](../td3/review-A.md)).

## 6. Step 6 — Each figure of slide 3 linked to its evidence

_To fill (pair C), with a link to [`td3/slide3-sources.md`](../td3/slide3-sources.md): who followed the three links, and the result._

## 7. Observed facts and hypotheses

- **Observed:** every failure of every model, the day model included, is on a question with an age filter (28 failures, `td3/slides-B.md` slide 1).
- **Observed:** L5 is 20 of 20 even though the day model alone is wrong on C18 and C19, because `gpt-oss-120b` and `gpt-oss-20b` agree there.
- **Hypothesis:** _to fill (cause of the age errors; why the errors of `gpt-oss-20b` and of the day model fall on different questions)._

## 8. Limits

_To fill (group). At least:_
- the 20 questions are neither independent nor drawn from real traffic;
- the reference values exist only on this test bench;
- the routing rule was written and evaluated on the same 20 questions;
- the day-model lines are replayed and the 404 calls are derived;
- E and A are assumptions;
- the costs are API-equivalent costs, not money spent;
- 20 questions give no general error rate and no permanent ranking of the models.

## 9. Oral

- Time: 16:30, Friday 11 December 2026 (the slot had moved; the oral was given in French).
- Members present: all six (Benjamin, Antonin, Jean-Walter, Noé, Emma, Bart).
- Questions asked (4):
  1. What is the project for, in general: what is the use of what we measure?
  2. "Show us an abstention in the CSV files." _To complete: file and line shown._
  3. If the project were put online, how would we detect and prevent errors?
  4. _To complete._
- Assessment: _to complete if communicated._

## 10. Contributions

| Member | Pair | Work | Main files |
|---|---|---|---|
| Benjamin | A | Step 1 done together with Antonin on one computer (commits from Benjamin's account): data of the day copied, configuration table and cost of every call, call computed by hand, kit template updated; review A (independent recomputation of B's decision and modified table) | `td3/build_table_td3.py`, `td3/configuration-table-td3.csv`, `td3/cost-per-call-td3.csv`, `td3/README.md`, `td3/review-A.md`, `td3/review_a_check.py` |
| Antonin | A | Same work as Benjamin, on the same computer | same as Benjamin |
| Jean-Walter | B | _to fill (pair B)_ | `td3/decision.md`, `td3/decision_b.py`, `td3/slides-B.md`, `td3/modified-case.md`, `td3/modified-case-table.csv`, `td3/review-B.md` |
| Noé | B | _to fill (pair B)_ | same |
| Emma | C | _to fill (pair C)_ | `td3/analysis.md`, `td3/analysis_c.py`, `td3/slide3-sources.md`, `td3/review-C.md` |
| Bart | C | _to fill (pair C)_ | same |

## 11. AI assistance

_To fill (group): declared use of AI assistance for TD 3, with a link to [`prompts-en.md`](../prompts-en.md) section 3._

## 12. Next steps

_To fill (group)._
