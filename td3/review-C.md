# Review C: pair C recomputes one cost line of pair A

**Reviewers:** Emma and Barthélemi STOLTZ (pair C), on 11/12/2026, during the cross-review.
**Reviewed:** line L4 (2-of-3 quorum of TD 2) of `td3/configuration-table-td3.csv`, pair A (Benjamin, Antonin).
**Recomputation:** `python td3/review_c_check.py` (from the repository root; no network, no key). It does not use pair A's script: it starts from `td1/traces-td1.csv` and `td3/day-prices.csv` only, with exact arithmetic (`Decimal`).

## 1. What we recomputed

Panel: `openai/gpt-oss-120b`, `cohere/north-mini-code:free`, `qwen/qwen3.8-27b`.

| Column | Pair A | Pair C | Match |
|---|---:|---:|---|
| `attempts` | 65 | 65 | yes |
| `access_failures` | 6 | 6 | yes |
| `known_usage_attempts` | 59 | 59 | yes |
| `costed_attempts` | 39 | 39 | yes |
| `input_tokens` | 35960 | 35960 | yes |
| `output_tokens` | 10186 | 10186 | yes |
| `known_subtotal_usd_ex_tax` | 0.02735676 | 0.02735676 | yes |
| `api_equivalent_usd_ex_tax` | N/A | N/A | yes |

## 2. What we found

1. **No error of figure** on this line.
2. The total is correctly N/A: 20 of the 59 answered calls are from `north-mini`, which has no paid route of the same model (`td3/day-prices.csv` line 5). The coverage is 39 of 59 and the price of another model is not used.
3. The known part alone is 0.001367838 USD per question, already about 4.5 times the full cost of our routing rule L6 (0.000306844), while L4 gets 14 of 20 right against 20 of 20. This supports the decision not to retain L4.

## 3. What was fixed

Nothing: no figure needed a correction.
