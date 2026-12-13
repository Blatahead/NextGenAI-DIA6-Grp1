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

## 2. Step 2 — The outcomes and the decision (Pair B)

Details: [`td3/decision.md`](../td3/decision.md); every figure is printed by `python td3/decision_b.py` ([`td3/decision-b-output.txt`](../td3/decision-b-output.txt)).

### 2.1 Outcomes checked
`td3/decision_b.py` reads the traces on its own (last attempt of each model on each question), applies our `vote_k_sur_n` to the quorums and `choose()` to L6, and compares each count with A's table. It stops on an `assert` if one count differs. **No discrepancy with pair A** on any of the 7 lines. Every failure of every model, the day model included, is on a question with an age filter.

### 2.2 Use case, E and A
- **Use case:** the internal dashboard of the shop's sales team. The figures are read by the team to plan campaigns; they are not shown to a customer and trigger no payment. This is the low-stakes row "Internal dashboard" of our TD 2 rule (`td2/C-routing/routing-rule-td2.md`, section 2).
- **E = 100 USD** per error: 2 analyst hours to find, correct and re-send a wrong figure, at 50 USD per hour.
- **A = 12.50 USD** per abstention: 15 minutes of an analyst who writes and checks the SQL by hand.
- The 50 USD hour and both durations are **assumptions of the sub-group**, not measured ([`decision.md`](../td3/decision.md) lines 32–34). The ratio E / A = 8 is what drives the decision.

### 2.3 Total cost per question
Total per question = calls per question + (wrong / 20) × E + (no answer / 20) × A. The calls are the API equivalent of A's table; real spend (0 USD) is never added.

| Line | Calls / question (USD) | Wrong | No answer | **Total / question (USD)** |
|---|---:|---|---|---:|
| L6 routing rule of TD 2 | 0.000306844 | 0 of 20 | 0 of 20 | **0.000306844** |
| L2 `gpt-oss-120b` alone | 0.000377358 | 0 of 20 | 0 of 20 | **0.000377358** |
| L1 `gpt-oss-20b` alone | 0.000200773 | 2 of 20 | 0 of 20 | **10.000200773** |
| L3 day model alone | N/A | 2 of 20 | 0 of 20 | **N/A** (errors alone: 10) |
| L4 2-of-3 of TD 2 | N/A (known ≥ 0.001367838) | 2 of 20 | 4 of 20 | **N/A** (errors + abstentions: 12.50) |
| L5 2-of-3 of the day | N/A (known ≥ 0.000578131) | 0 of 20 | 0 of 20 | **N/A** |
| L7 3-of-5 of TD 2 | N/A (known ≥ 0.001568611) | 1 of 20 | 6 of 20 | **N/A** (errors + abstentions: 8.75) |

### 2.4 Recommendation and its check
**L6, our TD 2 routing rule** (`gpt-oss-20b` without age, `gpt-oss-120b` with age): the lowest total that can be computed.
- Against L1: 2 of 20 wrong cost 10 USD per question; L1 would win only if E were below 0.00106 USD (§3).
- Against L2: same 0 of 20 wrong, 0.000070514 USD more per question.
- Against L5: its known part alone (0.000578131) is already above L6, and the day model has no endpoint today (`td3/day-prices.csv` line 7).
- L4 and L7 return a wrong consensus on C10 (L4 also on C09) and abstain on 4 to 6 questions.

**The check that goes with it** ([`decision.md`](../td3/decision.md) §4): the SQL runs read-only in the sandbox, and a failure or a non-integer gives an abstention; on every age question the SQL also runs on the TD 2 boundary fixture (expected 110 cents) and the partition invariant, and a failure gives an abstention; the dashboard shows the route and the model of each figure. L6 is acceptable only because the use case is low-stakes.

### 2.5 The three slides
[`td3/slides-B.md`](../td3/slides-B.md) (Marp): 1. who answers what, 6 models × 20 questions; 2. what the vote decides, with and without the day model; 3. the decision for the internal sales dashboard. The French version used at the oral is [`td3/slides-td3-fr.pdf`](../td3/slides-td3-fr.pdf), rebuilt from the repository by `python td3/build_slides_td3.py`.

### 2.6 What worked, what failed
- **What worked:**
  - `td3/decision_b.py` rebuilt the 7 lines from the traces on its own and stops on an `assert` if one count differs from A's table: no discrepancy, so the decision rests on checked counts, not on copied ones.
  - The same script writes the modified table, so Step 5 was a re-run with the withdrawal applied, not a second hand-made table. Pair A recomputed both tables independently and found the same figures ([`review-A.md`](../td3/review-A.md)).
  - Our review of C ([`review-B.md`](../td3/review-B.md)) took the costs from A's per-call file instead of C's script: the tipping points and intervals of C matched at the precision C gives.
- **What failed or was corrected:**
  - `td3/analysis.md` §2 still held the placeholder for our use case and E ("_[use case and E from pair B …]_"), flagged by A and by us. We filled it during review B (internal sales dashboard, E = 100 USD, about 94,000 × E*, so L6 applies) and told pair C.
  - C's analysis was written before Step 5 and had no tipping point for the modified case. We added both thresholds (L1 cheaper than L6 if A > 20.0002 USD or E < 62.4988 USD) to `review-B.md` and to `modified-case.md` §4, which until then gave only A > 20 USD.
  - The report skeleton was not yet on `main` when our files were done, so pair A drafted §2 and §5 from them. We re-read both against `decision.md`, `modified-case.md` and `decision-b-output.txt` and kept them as they are.
  - E and A remain assumptions of the sub-group (§8); after the withdrawal the margin of the decision is small (×1.6 on E instead of ×94,000).

## 3. Step 3 — The analysis (Pair C)

Details: [`td3/analysis.md`](../td3/analysis.md); every figure is printed by `python td3/analysis_c.py`.

### 3.1 Tipping points
- **L1 against L6, the cost of an error moves.** L6 costs 0.000106071 USD more per question and avoids 2 wrong answers out of 20; neither line abstains, so A cancels out. 2/20 × E = 0.000106071 gives **E* = 0.00106071 USD**. Our E (100 USD) is about 94,000 × E*, so L6 applies.
- **L2 against L6, the price moves.** Both have 0 of 20 wrong, so E cannot separate them. L6 stays cheaper while the price of `gpt-oss-20b` is below **1.9175 ×** today's price (0.3260 / 0.6903 USD per million input / output tokens).

### 3.2 Uncertainty
95 % Wilson interval (n = 20, z = 1.96) of the frequency of wrong answers:

| Configuration | Observed | 95 % interval |
|---|---|---|
| L6 (and L2) | 0 of 20 | 0 % to 16.1 % |
| L1 | 2 of 20 | 2.8 % to 30.1 % |

Read again at the upper bound: if L6 is at 16.1 % while L1 stays at its observed 10 %, L1 is cheaper whatever E is, and the recommendation does not hold. If both are at their upper bound, L6 stays cheaper when E is above 0.00076 USD. The two intervals overlap: twenty questions do not prove that L6 makes fewer errors than L1. This is why the decision keeps its check (§2.4) and asks for a new measurement on more questions.

### 3.3 What worked, what failed
- **What worked:**
  - `td3/analysis_c.py` prints every figure of the analysis from the TD 1 traces and the prices of the day; its three costs per question are identical to A's table.
  - Pair B recomputed the tipping points and intervals from A's per-call file, without our script: no difference ([`review-B.md`](../td3/review-B.md)).
  - L2 and L6 both have 0 wrong answers, so the cost of an error could not separate them: we moved the price of `gpt-oss-20b` instead.
- **What failed or was corrected:**
  - We wrote the analysis before pair B's decision was on `main`, so the sentence on our use case stayed a placeholder. Pair A flagged it and pair B filled it during review B.
  - For the same reason the analysis has no tipping point for the modified case; pair B added both thresholds (`review-B.md`, point 5).
  - The prices and the list of age questions are typed by hand in `analysis_c.py`. They match the data of the day, but the script would not follow a new price file or a new rule. Left as it is and noted.
  - At the upper bound of L6 (16.1 %) against the observed rate of L1, the recommendation does not hold: our twenty questions cannot settle it, only the check and more questions can.

## 4. Step 4 — The cross-review

| Review | Reviewers | Recomputed | Found | Fixed |
|---|---|---|---|---|
| [`review-A.md`](../td3/review-A.md) | A (Benjamin, Antonin) | B's decision (7 lines, total per question) and the 7 lines of the modified table, with `td3/review_a_check.py` | No error of figure. Convention on the L2 subtotal in the modified case, `nature` label, placeholder in `analysis.md`, Step 5 done by B | Nothing in B's files. Placeholder passed to C |
| [`review-B.md`](../td3/review-B.md) | B (Jean-Walter, Noé) | C's tipping points and intervals, with `td3/review_b_check.py` (costs read from A's per-call file, not from C's script) | No error of figure. Placeholder left in `analysis.md` §2; the upper bound of L6 read with our E (16.11 USD per question); prices and age set typed by hand in `analysis_c.py`; no tipping point for the modified case | Placeholder filled in `analysis.md` §2 (C told). Thresholds of the modified case added: L1 cheaper than L6 if A > 20.0002 USD or E < 62.4988 USD |
| [`review-C.md`](../td3/review-C.md) | C (Emma, Bart) | A's line L4, with `td3/review_c_check.py` (from the traces and the prices only) | No error of figure: the 8 columns match (65 attempts, 6 failures, 39/59 coverage, known subtotal 0.02735676, total N/A) | Nothing to fix |

Commits (full hashes, all on `main`):

| Pair | Work before the review | Review |
|---|---|---|
| A | `c19ece690b645028ecac6ce4ad0dc317ccb8ae25` | `5944a7d2fc303f96d46bdfaacfd481f1dffcc3b4` |
| B | `d4837111b6f9e6222cb94736a1ceaa19f5eb53cf` | `ec0c2d60da93d371fff8f8459c31f8a35e9303db` |
| C | `d3774152e44fa057e29cef318cae403fe4a92bc5` | `5edad4cc65ad5d0dea53da6e211ed45c815a5830` |

## 5. Step 5 — The modified case of the day: `gpt-oss-120b` withdrawn

Details: [`td3/modified-case.md`](../td3/modified-case.md); new table [`td3/modified-case-table.csv`](../td3/modified-case-table.csv) (same columns; the first table is kept as it is).

**How the fact is applied** (no network call): every call of `gpt-oss-120b` becomes one refused call per question (HTTP 404, no value, no token, cost 0), counted in attempts and access failures. Quorums keep n and k, and the withdrawn member does not vote. L6 keeps its text: an age question gets the 404, `choose()` is asked again without the two `gpt-oss-120b` routes, and since our rule validates no substitute for age, it **abstains**.

| Line | Right / wrong / no answer | Calls / question (USD) | **Total / question (USD)** | Change from the first table |
|---|---|---:|---:|---|
| L6 routing rule | 10 / 0 / 10 | 0.000076854 | **6.250076854** | the 10 age questions now abstain |
| L1 `gpt-oss-20b` alone | 18 / 2 / 0 | 0.000200773 | **10.000200773** | none |
| L2 `gpt-oss-120b` alone | 0 / 0 / 20 | 0 | **12.5** | every call refused |
| L5 2-of-3 of the day | 16 / 0 / 4 | N/A | **N/A** (abstentions 2.50) | loses C02, C11, C18, C19 |
| L4 2-of-3 of TD 2 | 10 / 2 / 8 | N/A | **N/A** (15) | loses C02, C08, C11, C16 |
| L7 3-of-5 of TD 2 | 11 / 1 / 8 | N/A | **N/A** (10) | loses C09, C16 |
| L3 day model alone | 18 / 2 / 0 | N/A | **N/A** (10) | none |

**New decision:** L6 stays, its text unchanged, at 6.250076854 USD per question; what changes is that half of the questions (all the age questions) now go to an analyst. L1 answers them but its 2 wrong answers cost 10 USD per question, more than the 6.25 USD of abstentions. L5 cannot be deployed: the day model has no endpoint.

**Cost of the withdrawal:** 6.250076854 − 0.000306844 = **6.24977 USD per question**, almost all of it abstentions (124.995 USD over the 20 questions). The margin is now small: L1 becomes cheaper than L6 if A > 20.0002 USD or if E < 62.4988 USD (`td3/review-B.md`, point 5).

Pair A recomputed the 7 lines and the totals independently and found the same figures ([`review-A.md`](../td3/review-A.md), `python td3/review_a_check.py`).

## 6. Step 6 — Each figure of slide 3 linked to its evidence

[`td3/slide3-sources.md`](../td3/slide3-sources.md) (pair C) links each of the 18 figures of slide 3 to its file and line, and follows the L6 cost per question down to the tokens (21 calls, lines 191–211 of `td3/cost-per-call-td3.csv`, one call by hand).

**Check by another pair:** Benjamin ZILBER (pair A) followed three links: the L6 cost per question (0.000306844 USD, `td3/configuration-table-td3.csv` line 7), the tipping point (E* = 0.00106071 USD, `td3/analysis.md` §2) and the interval of L6 (0 % to 16.1 %, `td3/analysis.md` §3). Result: **found, 3 of 3**, also in the output of `python td3/analysis_c.py`.

## 7. Observed facts and hypotheses

- **Observed:** every failure of every model, the day model included, is on a question with an age filter (28 failures, `td3/slides-B.md` slide 1).
- **Observed:** L5 is 20 of 20 even though the day model alone is wrong on C18 and C19, because `gpt-oss-120b` and `gpt-oss-20b` agree there.
- **Observed:** in TD 1, 26 of the 50 cells with an age filter failed and 0 of the 50 cells without one (`td1/model-question-comparison-en.csv`, 5 models × 20 questions). With the 2 errors of the day model, this gives the 28 failures of slide 1.
- **Observed:** the day model returns on C18 and C19 exactly the wrong values of `dots` in TD 1: 25290 and 0 (`td3/traces-day-model.csv`; `td1/model-question-comparison-en.csv` lines 99 and 100). Its SQL keeps only the orders placed on the 25th birthday (C18), and only the customers born exactly 25 years before the reference date (C19).

Hypotheses of the sub-group (all six members), not tested:

1. **The age errors come from turning "exactly 25 years old" into a filter on the birth date.** A question without age only needs a date range and a sum, and every model gets these right. A question with age needs a window of birth dates whose bounds depend on a reference date or on each order date. This is where the SQL of every failing model goes wrong. _To test:_ give the models the formula of the completed age in the prompt, and see whether the age errors disappear.
2. **The models do not make the same mistake.**
   - `gpt-oss-20b` gets the arithmetic of the window wrong: 1 year subtracted instead of 25 on C02, a 5-year range on C11 (`td1/model-question-comparison-en.csv` lines 23 and 32).
   - The day model (and `dots`) reads "exactly 25" as "a birthday on that day".
   - The two readings fail on different questions (C02 and C11 against C18 and C19) and give different wrong values. In L5, `gpt-oss-120b` always agrees with whichever of the two is right, so the vote stays at 20 of 20. _To test:_ run each model several times on the same question. A reading that comes back every time is a habit of the model; a reading that changes is chance.
3. **The vote does not protect against a shared reading.** On C10, `north-mini`, `qwen` and `dots` all return 119410 (TD 2 wrong consensus), with three different SQL queries that all leave out the same customers (`td1/model-question-comparison-en.csv`, explanations of C10). When several models share one reading of the question, the quorum turns the error into a consensus. Only a check that does not depend on the models (boundary fixture, partition invariant, TD 2) catches it. _To test:_ count, over more questions, how often two members of a panel return the same wrong value.
4. **The day model and `dots` may share the same base or the same training data**, given their identical wrong values on C18 and C19. Two questions are not enough to say so. _To test:_ compare their answers on the other age questions.

## 8. Limits

- The 20 questions are neither independent nor drawn from real traffic, and each cell was run once.
- The reference values exist only on this test bench: in production a new question has no reference to compare with.
- The routing rule was written from the results on these 20 questions and then evaluated on them: its 0 of 20 is probably optimistic.
- The day-model lines are replayed (run of 2026-09-25), and the 404 calls of the modified case are derived from our traces, not observed.
- E and A are assumptions of the sub-group; after the withdrawal, the decision changes if A goes above 20 USD or E below 62.50 USD.
- The costs are API-equivalent costs at the prices of 2026-12-02, not money spent; a price change moves the tipping points.
- Lines with `north-mini`, `dots` or the day model have no computable total (N/A): only a known subtotal.
- 20 questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.

## 9. Oral

- Time: 16:30, Friday 11 December 2026 (the slot had moved; the oral was given in French).
- Members present: all six (Benjamin, Antonin, Jean-Walter, Noé, Emma, Bart).
- Questions asked (3):
  1. What is the project for, in general: what is the use of what we measure?
  2. "Show us an abstention in the CSV files." We showed `td2/A-quorum/voting-tests-en.csv`, line 10: test T9, a 3-of-5 quorum where one member is unavailable and the four others split 2 against 2, so no value reaches 3 votes and the vote abstains (line 11, the next test, shows a k that is not a strict majority being refused).
  3. If the project were put online, how would we detect and prevent errors?
- Assessment: not communicated.

## 10. Contributions

| Member | Pair | Work | Main files |
|---|---|---|---|
| Benjamin | A | Step 1 done together with Antonin on one computer (commits from Benjamin's account): data of the day copied, configuration table and cost of every call, call computed by hand, kit template updated; review A (independent recomputation of B's decision and modified table) | `td3/build_table_td3.py`, `td3/configuration-table-td3.csv`, `td3/cost-per-call-td3.csv`, `td3/README.md`, `td3/review-A.md`, `td3/review_a_check.py` |
| Antonin | A | Same work as Benjamin, on the same computer | same as Benjamin |
| Jean-Walter | B | Steps 2 and 5 and review B done together with Noé on one computer (commits from Noé's account): outcomes of A's table checked from the traces, use case with E and A, total per question, recommendation with its check, three slides; modified case (new table, new decision, line-by-line difference, cost of the withdrawal); review B (independent recomputation of C's tipping points and intervals, placeholder of `analysis.md` filled, thresholds of the modified case added) | `td3/decision.md`, `td3/decision_b.py`, `td3/slides-B.md`, `td3/modified-case.md`, `td3/modified-case-table.csv`, `td3/review-B.md` |
| Noé | B | Same work as Jean-Walter, on the same computer | same as Jean-Walter |
| Emma | C | Steps 3 and 6 and review C done together with Bart (commits from Bart's account): tipping points, 95 % intervals and limits; sources of the figures of slide 3; review C (independent recomputation of A's line L4) | `td3/analysis.md`, `td3/analysis_c.py`, `td3/slide3-sources.md`, `td3/review-C.md`, `td3/review_c_check.py` |
| Bart | C | Same work, done together with Emma | same as Emma |

## 11. AI assistance

We used Claude Code as a coding assistant, not as a source of figures. The risk is the same as in our TD: a fluent answer can be wrong. So we applied to the AI the rule we apply to the models: every figure it helped produce is printed by a script that reads the traces, and every script was checked by another pair that did not use it (§4). The full log, one row per request, is in [`prompts-en.md`](../prompts-en.md), section 3 (rows dated 2026-12-11 to 2026-12-13).

| Member | Tool | Entries | Main uses |
|---|---|---:|---|
| Benjamin, with Antonin (same computer) | Claude Code | 2 | French slides of the oral (`td3/build_slides_td3.py`); explanations of the TD |
| Jean-Walter and Noé (same computer) | Claude Code | 4 | `td3/decision_b.py`, `td3/review_b_check.py`; drafts of `decision.md`, `modified-case.md`, `slides-B.md`; preparation of the oral; check of §2 and §5 of this report |
| Bart, with Emma (same computer) | Claude Code | 2 | `td3/analysis_c.py`, `analysis.md`; `td3/review_c_check.py`, `review-C.md`, `slide3-sources.md`; check of §3 of this report |

The pairs worked on one computer each, so some members have no row of their own.

## 12. Next steps

1. **More questions, from real traffic**, each run several times, to get error rates whose intervals no longer overlap (§3.2).
2. **Test the hypotheses of §7**: give the completed-age formula in the prompt; run the same model several times on the same question.
3. **Implement the check of §2.4 in code** (sandbox, boundary fixture, partition invariant) and run it on every age question before a figure is shown.
4. **In production:**
   - log the route, model, SQL and value of every figure;
   - check a sample by hand each week;
   - raise an alert when a model is withdrawn or a price changes, and re-run the table and the tipping points (`td3/build_table_td3.py` with the new `day-prices.csv`).
5. **Validate a second model for age**, so that a withdrawal like that of `gpt-oss-120b` no longer sends half of the questions to an analyst (6.25 USD per question).
