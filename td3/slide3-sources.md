# TD 3, step 6: each figure of slide 3 linked to its evidence (pair C: Emma, Bart)

Slide 3 is the third slide of [`slides-B.md`](slides-B.md). Commands are run from the root of the repository (no key, no network). Line numbers are those of the files at this commit.

## Figures

| Figure on the slide | Value | Evidence | Inputs |
|---|---|---|---|
| Cost of an error, E | 100 USD | [`decision.md`](decision.md) line 33 | Assumption of the sub-group: 2 analyst hours × 50 USD |
| Cost of an abstention, A | 12.50 USD | [`decision.md`](decision.md) line 34 | Assumption: 15 minutes × 50 USD per hour |
| Analyst hour | 50 USD | [`decision.md`](decision.md) line 32 | Assumption, not measured |
| L6, real spend | 0 USD | [`configuration-table-td3.csv`](configuration-table-td3.csv) line 7, columns `actual_spend_usd_ex_tax` and `actual_spend_evidence` | Groq Free plan |
| L6, API-equivalent cost per question | 0.000306844 USD | `python td3/analysis_c.py`; same value in [`configuration-table-td3.csv`](configuration-table-td3.csv) line 7 | See "One cost followed down to the tokens" below |
| L6, wrong and no answer | 0 of 20, 0 of 20 | [`configuration-table-td3.csv`](configuration-table-td3.csv) line 7 | `td1/traces-td1.csv`: `gpt-oss-20b` on C01, C03–C07, C12–C14, C20; `gpt-oss-120b` on C02, C08–C11, C15–C19 |
| L6, total per question | 0.000306844 USD | [`decision-b-output.txt`](decision-b-output.txt) line 69 | calls 0.000306844 + 0 error + 0 abstention |
| L2, API-equivalent and total per question | 0.000377358 USD | [`decision-b-output.txt`](decision-b-output.txt) line 65 | [`configuration-table-td3.csv`](configuration-table-td3.csv) line 3; prices [`day-prices.csv`](day-prices.csv) line 2 |
| L1, API-equivalent per question | 0.000200773 USD | [`configuration-table-td3.csv`](configuration-table-td3.csv) line 2 | prices [`day-prices.csv`](day-prices.csv) line 3 |
| L1, wrong answers | 2 of 20 | `td1/traces-td1.csv`, model `openai/gpt-oss-20b`, questions C02 and C11 | compared with `td1/reference-td1.csv` |
| L1, total per question | 10.000200773 USD | [`decision-b-output.txt`](decision-b-output.txt) line 64 | 0.000200773 + 2/20 × 100 |
| L5, known part of the cost per question | at least 0.000578 USD, total N/A | [`decision-b-output.txt`](decision-b-output.txt) line 68 | the day model has no paid route: [`day-prices.csv`](day-prices.csv) line 7 |
| Tipping point L1 / L6 | E = 0.00106 USD | `python td3/analysis_c.py`; [`analysis.md`](analysis.md) §2 | (0.000306844 − 0.000200773) / (2/20) |
| Tipping point L2 / L6 | price of `gpt-oss-20b` × 1.92 | `python td3/analysis_c.py`; [`analysis.md`](analysis.md) §2 | `td1/traces-td1.csv` tokens, [`day-prices.csv`](day-prices.csv) lines 2 and 3 |
| 95 % interval of L6, 0 of 20 wrong | 0 % to 16.1 % | `python td3/analysis_c.py`; [`analysis.md`](analysis.md) §3 | Wilson, n = 20, z = 1.96 |
| 95 % interval of L1, 2 of 20 wrong | 2.8 % to 30.1 % | `python td3/analysis_c.py`; [`analysis.md`](analysis.md) §3 | Wilson, n = 20, z = 1.96 |
| L6 after the withdrawal of `gpt-oss-120b`, total per question | 6.25 USD (6.250076854) | [`decision-b-output.txt`](decision-b-output.txt) line 112; [`modified-case-table.csv`](modified-case-table.csv) line 7 | 0.000076854 + 10/20 × 12.50 |
| Cost of the withdrawal per question | 6.25 USD (6.24977) | [`modified-case.md`](modified-case.md) line 67 | 6.250076854 − 0.000306844 |

## One cost followed down to the tokens: L6, 0.000306844 USD per question

1. [`cost-per-call-td3.csv`](cost-per-call-td3.csv), lines 191 to 211: the 21 calls of line L6 (20 answered, 1 refused at cost 0). Each line names its trace lines in `td1/traces-td1.csv` and its dated price.
2. Sums of those lines:

| Model | Input tokens | Output tokens | Price in / out, USD per million, 2026-12-02 | Cost, USD |
|---|---:|---:|---|---:|
| `gpt-oss-20b` | 6,384 | 1,255 | 0.17 / 0.36 ([`day-prices.csv`](day-prices.csv) line 3) | 0.00153708 |
| `gpt-oss-120b` | 6,430 | 3,490 | 0.33 / 0.71 ([`day-prices.csv`](day-prices.csv) line 2) | 0.00459980 |
| **Total** | | | | **0.00613688** |

3. Per question: 0.00613688 / 20 = **0.000306844 USD**.
4. One call by hand: question C01, `gpt-oss-20b` ([`cost-per-call-td3.csv`](cost-per-call-td3.csv) line 201, from `td1/traces-td1.csv` lines 120–124): (638 × 0.17 + 144 × 0.36) / 1,000,000 = **0.0001603 USD**.

## Check by a member of another pair

To follow three links before the commit: the L6 cost per question, the tipping point and one of the intervals.

Checked by: Benjamin ZILBER, pair A — result: found (3 of 3)

- L6 cost per question: 0.000306844 USD in [`configuration-table-td3.csv`](configuration-table-td3.csv) line 7 and in the output of `python td3/analysis_c.py`.
- Tipping point L1 / L6: E* = 0.00106071 USD in the output of `python td3/analysis_c.py` and in [`analysis.md`](analysis.md) §2, line 25.
- Interval of L6, 0 of 20 wrong: 0 % to 16.1 % in the output of `python td3/analysis_c.py` and in [`analysis.md`](analysis.md) §3, line 43.
