# TD 3 — Quantify and decide (11 Dec 2026)

Report: [`reports/td3.md`](../reports/td3.md). No new network call: everything runs on the TD 1 traces, the TD 2 vote and routing rule, and the data of the day.

## Where each file is

| File | Content | Pair |
|---|---|---|
| `day-prices.csv` | Data of the day, as received at 13:30: dated prices of the paid routes (two updated on 2026-12-02) | — |
| `traces-day-model.csv`, `traces-day-model.jsonl` | Data of the day, as received: 20 replayed trace lines of the day model `inclusionai/ling-3.0-flash-sante:free` | — |
| `modified-case-en.md` | The modified case of the day, as received | — |
| `build_table_td3.py` | Step 1: the file that computes the configuration table | A (Benjamin, Antonin) |
| `configuration-table-td3.csv` | Step 1: the configuration table, 7 lines (6 required + the optional 3-of-5 quorum), columns of `kit/templates/configuration-comparison-en.csv` (pack 2026-12-07) plus `coverage` | A |
| `cost-per-call-td3.csv` | Step 1: one line per call of each configuration (columns of `kit/templates/cost-calculation-en.csv`), with its trace line and its dated price; each table total is the sum of these lines | A |
| `decision.md` | Step 2: outcomes checked against A's table, use case, total cost per question, recommendation and its check | B (Jean-Walter, Noé) |
| `decision_b.py`, `decision-b-output.txt` | Steps 2 and 5: script that checks A's outcomes (independent read of the traces, `vote_k_sur_n`), computes the costs and builds the modified table; its printout | B |
| `slides-B.md` | The 3 slides (Marp Markdown) | B |
| `slides-td3-fr.pdf`, `slides-td3-fr.html`, `build_slides_td3.py` | The same 3 slides, in French, for the oral (16:9 PDF). Every figure is read from the traces and tables of the repository by `python td3/build_slides_td3.py`, which writes the HTML; the PDF is that HTML printed with Chrome (`--headless --print-to-pdf`). The figures of slide 3 are those of `slide3-sources.md` | A |
| `modified-case.md`, `modified-case-table.csv` | Step 5: modified case (`gpt-oss-120b` withdrawn), new table, new decision, difference line by line | B |
| `analysis.md`, `analysis_c.py` | Step 3: tipping point, uncertainty, limits; the script prints every figure of `analysis.md` (`python td3/analysis_c.py`) | C (Emma, Bart) |
| `slide3-sources.md` | Step 6: each figure of slide 3 linked to its file and line, the L6 cost followed down to the tokens, and the check by a member of another pair | C (check: A) |
| `review-A.md`, `review-B.md`, `review-C.md` | Step 4: cross-review | A, B, C |
| `review_a_check.py` | Step 4: pair A's independent recomputation of B's decision and modified table (`python td3/review_a_check.py`) | A |
| `review_b_check.py`, `review-b-output.txt` | Step 4: pair B's independent recomputation of C's tipping points and intervals (`python td3/review_b_check.py`) and its printout | B |
| `review_c_check.py` | Step 4: pair C's independent recomputation of A's line L4 (`python td3/review_c_check.py`) | C |

## Rebuild everything

From the root of the repository (Python 3, standard library only, no key, no network), in this order:

```bash
python td3/build_table_td3.py    # Step 1 (A): configuration table and cost of every call
python td3/decision_b.py         # Steps 2 and 5 (B): outcomes check, costs, modified table
python td3/analysis_c.py         # Step 3 (C): tipping points and intervals
python td3/review_a_check.py     # Step 4: review A
python td3/review_b_check.py     # Step 4: review B
python td3/review_c_check.py     # Step 4: review C
python td3/build_slides_td3.py   # French slides (HTML; the PDF is printed from it)
```

Checked on a fresh clone of `main` (11 Dec 2026): every command ends without error and the CSV files it rewrites are byte-identical to the committed ones.

## Rebuild the table

From the root of the repository (Python 3, standard library only, no key, no network):

```bash
python td3/build_table_td3.py
```

It reads `td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td1/reference-td1.csv`, `td3/day-prices.csv`, `kit/questions-td1.json`, our `vote_k_sur_n` (`kit/skeleton-multi-llm-en.py`) and our routing rule as code (`choose()` in `kit/atelier-routage.py`), and rewrites `td3/configuration-table-td3.csv` and `td3/cost-per-call-td3.csv`.

Line 6 is our TD 2 rule (`td2/C-routing/routing-rule-td2.md`): the script calls `choose()` of `kit/atelier-routage.py` for each question, with all routes available and the internal-dashboard checks, so the written rule and the code give the same model on each question: no age → `openai/gpt-oss-20b` (C01, C03–C07, C12–C14, C20), age → `openai/gpt-oss-120b` (C02, C08–C11, C15–C19).

Our sub-group did not replace any model in TD 1: lines 2, 4 and 5 use `openai/gpt-oss-120b`.

## One call computed by hand (prices of the day)

| | |
|---|---|
| Question | C01, "What is the revenue excluding VAT, in euro cents, of the orders placed from 2026-03-01 00:00:00 to 2026-06-01 00:00:00?" |
| Model | `openai/gpt-oss-120b` (Groq), cell `groq:openai/gpt-oss-120b:C01`, attempt 1, HTTP 200 |
| Trace line | `td1/traces-td1.csv`, lines 2–5 (first data row; the SQL spans several lines) |
| Input tokens | `tokens_prompt` = 638 |
| Output tokens | `tokens_completion` = 101 (`tokens_reasoning` = 19 is already inside it on Groq: not added) |
| Input price | 0.33 USD ex tax per million tokens, Groq Developer, 2026-12-02, `td3/day-prices.csv` line 2 (source https://console.groq.com/docs/models) |
| Output price | 0.71 USD ex tax per million tokens, same line |
| Calculation | (638 × 0.33 + 101 × 0.71) / 1,000,000 = (210.54 + 71.71) / 1,000,000 = 282.25 / 1,000,000 |
| Result | **0.00028225 USD ex tax** (API equivalent) |

The same call in `td3/cost-per-call-td3.csv` (line `L2 openai/gpt-oss-120b alone`, `C01`): 0.00028225. Real spend of this call: 0 USD, Groq Free plan (`td1/notes/run-notes-td1.md`, "Counters after the batch", row A); the two columns are not added. With the old kit prices of 2026-10-05 (0.15 / 0.60) the same call gave (638 × 0.15 + 101 × 0.60) / 1,000,000 = 0.0001563 USD: a table built with those prices is wrong today.
