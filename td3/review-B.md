# Review B: pair B recomputes the analysis of pair C

**Reviewers:** Jean-Walter GERARD and Noé PAYAN (pair B), on 11/12/2026, during the cross-review.
**Reviewed:** `td3/analysis.md` and `td3/analysis_c.py` (Step 3), pair C (Emma, Bart), at commit `d377415` (PR #28).
**Recomputation:** `python td3/review_b_check.py` (from the repository root; no network, no key); full printout in [`review-b-output.txt`](review-b-output.txt).

The recomputation does not use C's script:

- the costs come from pair A's per-call file `td3/cost-per-call-td3.csv`, one priced line per call. C instead recomputes them from `td1/traces-td1.csv`, with the prices typed in its code;
- the questions with age are the ones that `choose()` (`kit/atelier-routage.py`) sends to `gpt-oss-120b` on line L6 in pair A's table. C uses a list typed by hand;
- the arithmetic is exact (`Decimal`), and the Wilson bound is written again from its formula.

## 1. What we recomputed

| Figure of `analysis.md` | C | Recomputed by B | Match |
|---|---:|---:|---|
| L6 − L1, cost of the calls per question | 0.000106071 | 0.000106071 | yes |
| **Tipping point L1 / L6**: E* = (L6 − L1) / (2/20) | **0.00106071 USD** | **0.00106071 USD** | yes |
| Check: at E*, total of L1 = total of L6 | — | 0.000306844 = 0.000306844 | yes |
| L2 − L6, cost of the calls per question | 0.000070514 | 0.000070514 | yes |
| **Price factor L2 / L6**: f = cost of `120b` on the 10 no-age questions / cost of `20b` on the same questions | **1.9175** | **1.9175059** | yes |
| `gpt-oss-20b` price at f, input / output (USD per million) | 0.3260 / 0.6903 | 0.32598 / 0.69030 | yes |
| Check: L6 with the `20b` prices × f = L2 | — | 0.000377358 = 0.000377358 | yes |
| Wilson 95 %, 0 of 20 (L6, L2) | 0 % to 16.1 % | 0 % to 16.113 % (closed form z²/(n+z²) = 0.1611) | yes |
| Wilson 95 %, 2 of 20 (L1) | 2.8 % to 30.1 % | 2.787 % to 30.104 % | yes |
| Both at their upper bound: L6 is cheaper when E > | 0.00076 USD | 0.00075815 USD | yes |
| L6 at its upper bound, L1 at its observed 10 %: L1 is cheaper whatever E | yes | 0.000106071 + (0.1611 − 0.10) × E > 0 for every E ≥ 0 | yes |

The two inputs that `analysis_c.py` types by hand are also right today:

- the prices 0.33 / 0.71 and 0.17 / 0.36 are those of `td3/day-prices.csv` (2026-12-02);
- the `AGE` set (C02, C08–C11, C15–C19) is exactly the set of questions that the routing code sends to `gpt-oss-120b`.

## 2. What we found

1. **No error of figure.** Every figure of `analysis.md` that we recomputed is equal to ours at the precision C gives.
2. **Placeholder not filled** (§2, end of "L1 against L6"): "Our use case: _[use case and E from pair B …]_. It is _[above / below]_ the tipping point, so _[configuration]_ applies." Pair A had flagged it too (`review-A.md`, point 4). The answer is in `td3/decision.md` §2: internal sales dashboard, E = 100 USD, that is about 94,000 × E*, so L6 applies.
3. **The upper bound, read with our E.** C writes that at the upper bound of L6 "the recommendation does not hold". With E = 100 USD this means 16.11 USD per question in errors for L6, against 10 USD observed for L1. This is the reason `decision.md` keeps the deterministic check on the age questions (fixture + invariant): **the decision rests on the check, not on 0 of 20 alone.** No change is needed in C's text, which already says "It must keep its check".
4. **Inputs typed by hand in `analysis_c.py`** (`PRICE`, `AGE`). They are right today, but the script will not follow a new `day-prices.csv` or a change of the routing rule, while pair A's script reads both. This is a robustness remark, not an error: it is left as it is, and noted here.
5. **The modified case has no tipping point in `analysis.md`.** C's analysis was written before Step 5. We add the two thresholds of the new decision (`td3/modified-case-table.csv`, L1 against L6 after the withdrawal of `gpt-oss-120b`: 2 of 20 wrong against 10 of 20 with no answer):
   - with E = 100 USD, L1 becomes cheaper than L6 when **A > 20.0002 USD** (ours: 12.50);
   - with A = 12.50 USD, L1 becomes cheaper than L6 when **E < 62.4988 USD** (ours: 100).

   Our modified recommendation (L6) holds, but with a much smaller margin than in the first table (×1.6 on E, instead of ×94,000).

## 3. What was fixed

- **`td3/analysis.md` §2:** the placeholder is replaced by our use case, our E and the configuration that applies (point 2). It is the only change made to C's files, and pair C has been told.
- Points 3 and 4: no change, written here.
- Point 5: the thresholds are written here and in `td3/modified-case.md` (§4 already gave A > 20 USD; E < 62.50 USD is added).
