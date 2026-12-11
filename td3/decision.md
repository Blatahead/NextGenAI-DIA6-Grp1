# TD 3, step 2: outcomes and decision (pair B: Jean-Walter, Noé)

Every figure below is printed by `python td3/decision_b.py` (from the root of the repository, no key, no network); full printout in [`decision-b-output.txt`](decision-b-output.txt). Inputs: pair A's table [`configuration-table-td3.csv`](configuration-table-td3.csv) (prices of the day, 2026-12-02), `td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td1/reference-td1.csv`.

## 1. Outcomes: checked, not recomputed from scratch

The script reads the traces on its own (last attempt of each model on each question), compares each value with our reference, and rebuilds every line of A's table:

- **single model** (L1, L2, L3): value of the model vs the reference;
- **quorum** (L4, L5, L7): our `vote_k_sur_n` (`kit/skeleton-multi-llm-en.py`) on the members' last attempts. A member with no value stays in n and does not vote. Each vote is cross-checked against a plain re-implementation of the contract;
- **L5**: the 20 lines of the day model (`td3/traces-day-model.csv`) are added to the trace table before the vote;
- **routing** (L6): `choose()` of `kit/atelier-routage.py`, as in A's script.

| Line | Configuration | Right | Wrong | No answer | Same as A's columns `correct` / `incorrect` / `abstentions` |
|---|---|---|---|---|---|
| L1 | `gpt-oss-20b` alone | 18 of 20 | 2 of 20 (C02, C11) | 0 of 20 | yes |
| L2 | `gpt-oss-120b` alone | 20 of 20 | 0 of 20 | 0 of 20 | yes |
| L3 | day model `ling-3.0-flash-sante:free` alone | 18 of 20 | 2 of 20 (C18, C19) | 0 of 20 | yes |
| L4 | 2-of-3 quorum of TD 2 (`120b`, `north-mini`, `qwen`) | 14 of 20 | 2 of 20 (C09, C10) | 4 of 20 (C15, C17, C18, C19) | yes |
| L5 | 2-of-3 quorum of the day (`120b`, `20b`, day model) | 20 of 20 | 0 of 20 | 0 of 20 | yes |
| L6 | routing rule of TD 2 (no age → `20b`, age → `120b`) | 20 of 20 | 0 of 20 | 0 of 20 | yes |
| L7 | 3-of-5 quorum of TD 2 (optional) | 13 of 20 | 1 of 20 (C10) | 6 of 20 (C02, C11, C15, C17, C18, C19) | yes |

**No discrepancy with pair A** (the script stops on an `assert` if one count differs). Every failure of every model, the day model included, is on a question with an age filter.

## 2. Use case and cost of an error / of an abstention

**Use case: the internal dashboard of the shop's sales team.** Each week the dashboard shows revenue figures (by period, by product, by customer age band) asked in natural language and answered by the LLM with a SQL query on the shop database. The figures are read by the team to plan campaigns; they are **not shown to a customer and do not trigger any payment**. This is the low-stakes use of our TD 2 rule (`td2/C-routing/routing-rule-td2.md`, section 2, row "Internal dashboard").

| | Value | Where the figure comes from |
|---|---|---|
| Cost of one analyst hour | 50 USD | **Assumption of the sub-group**, round order of magnitude of a loaded hourly cost; not measured, no company data on this test bench. To be replaced by the real figure of the company. |
| **E = cost of one error** | **100 USD** | A wrong figure is not visible when it is shown: it is found later, when a figure does not match. 2 analyst hours to trace it, correct it and re-send the weekly report (2 × 50). The time is an assumption; our TD 2 work on C10 (delta query, `td2/B-consensus/`) shows that tracing a wrong value is real work. |
| **A = cost of one abstention** | **12.50 USD** | The question goes to an analyst who writes and checks the SQL by hand: 15 minutes (0.25 × 50). Assumption, close to what writing and cross-checking one reference query cost us in TD 1 (`td1/reference-td1.csv`, columns `written_by` / `checked_by`). |

The ratio E / A = 8 is the figure that matters: an undetected error costs eight times an honest "no answer".

## 3. Total cost per question

    total per question = cost of the calls per question + (wrong / 20) × E + (no answer / 20) × A

Cost of the calls = A's column `api_equivalent_per_question_usd_ex_tax` (API equivalent at the prices of 2026-12-02, USD ex tax). Real spend is 0 USD on every line (free plans, A's column `actual_spend_evidence`); the two columns are never added.

| Line | Calls / question (USD) | Wrong | No answer | Errors + abstentions (USD) | **Total / question (USD)** |
|---|---:|---|---|---:|---:|
| L1 `gpt-oss-20b` alone | 0.000200773 | 2 of 20 | 0 of 20 | 10 + 0 = 10 | **10.000200773** |
| L2 `gpt-oss-120b` alone | 0.000377358 | 0 of 20 | 0 of 20 | 0 | **0.000377358** |
| L6 routing rule of TD 2 | 0.000306844 | 0 of 20 | 0 of 20 | 0 | **0.000306844** |
| L3 day model alone | N/A | 2 of 20 | 0 of 20 | 10 + 0 = 10 | **N/A** |
| L4 2-of-3 quorum of TD 2 | N/A (known subtotal 0.001367838, coverage 39/59) | 2 of 20 | 4 of 20 | 10 + 2.50 = 12.50 | **N/A** |
| L5 2-of-3 quorum of the day | N/A (known subtotal 0.000578131, coverage 40/60) | 0 of 20 | 0 of 20 | 0 | **N/A** |
| L7 3-of-5 quorum of TD 2 | N/A (known subtotal 0.001568611, coverage 59/99) | 1 of 20 | 6 of 20 | 5 + 3.75 = 8.75 | **N/A** |

Reading: N/A means that at least one model of the line has no dated paid route (`north-mini`, `dots`, day model: `td3/day-prices.csv`). The known subtotal is a lower bound of the calls, not the cost of the line. Known subtotals per question = A's `known_subtotal_usd_ex_tax` / 20.

## 4. Recommendation

**L6, our TD 2 routing rule** (`gpt-oss-20b` on questions without age, `gpt-oss-120b` on questions with age), **with its check**: 0.000306844 USD per question, the lowest computable total.

- Against **L1**: same price range, but 2 of 20 wrong answers cost 10 USD per question. L1 would only be cheaper if E were below 0.00106 USD (tipping point of pair C, `td3/analysis.md` §2): our E is 100 USD.
- Against **L2**: same 0 of 20 wrong, 0.000070514 USD more per question. L2 becomes cheaper only if the price of `gpt-oss-20b` is multiplied by 1.92 (pair C).
- Against **L5** (also 20 of 20): its total is N/A, but its known part alone (0.000578131 per question, `120b` + `20b`) is already above L6, whatever the day model costs. And the day model cannot be called today: "no endpoint serves this model" (`td3/day-prices.csv`, line 7, 2026-12-02); its 20 lines are a replay of 2026-09-25.
- The quorums L4 and L7 are not an alternative: they return a **wrong consensus on C10** (and L4 on C09) and abstain on 4 to 6 questions.

**The check that goes with it** (rule of TD 2, row "Internal dashboard", made explicit):

1. The generated SQL runs read-only in the sandbox (`kit/sandbox_sqlite.py`); a query that fails, or returns no integer, gives no figure: abstention, the question goes to the analyst (cost A).
2. On every question with an age filter, before the figure is shown, the SQL of the model also runs on the **boundary fixture** of TD 2 (one invented customer born 2000-06-15, expected 110 cents by construction) and the **partition invariant** (the age filter summed over ages 0–130 must equal the revenue of all orders). Failure → abstention. These two checks need no reference value and no other model; in TD 2 they caught the shared C10 error that the vote accepted (`td2/B-consensus/td2-wrong-consensus-run.txt`, §4).
3. The dashboard shows the route used and the model on each figure, so that a later complaint can be traced.

A single model without a check is not proposed: L6 is acceptable here **only because the use case is low-stakes**. For a figure shown to a customer or an amount paid to a partner, our rule requires a quorum (2-of-2 `120b` + `20b` on age) or the reference query with human review, also for the next model of the rule.

**Limit of the decision.** 0 of 20 wrong does not prove an error rate of 0: the 95 % interval of L6 goes up to 16.1 % (pair C, `td3/analysis.md` §3). At that bound, L6 would cost about 16 USD per question in errors and L1 (observed 10 %) would be cheaper. The recommendation holds on the observed figures; the check of point 2 is what protects it on the age questions.

## 5. Reproduce

```bash
python td3/build_table_td3.py   # pair A: rewrites the table
python td3/decision_b.py        # pair B: checks the outcomes, costs; writes td3/modified-case-table.csv (step 5)
```
