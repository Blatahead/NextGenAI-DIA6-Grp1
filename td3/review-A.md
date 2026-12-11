# Review A: pair A recomputes the decision of pair B

**Reviewers:** Benjamin ZILBER and Antonin BIRON (pair A), on 11/12/2026, during the cross-review.
**Reviewed:** `td3/decision.md` (Step 2) and `td3/modified-case.md` with `td3/modified-case-table.csv` (Step 5), pair B (Jean-Walter, Noé), at commit `5e697f4` (merge of PR #29).
**Recomputation:** `python td3/review_a_check.py` (from the repository root; no network, no key). It does not use B's script `td3/decision_b.py`: it rebuilds the lines with pair A's own functions (`td3/build_table_td3.py`), applies the withdrawal of `openai/gpt-oss-120b` itself, and takes from B only E = 100 USD, A = 12.50 USD and B's reading of the routing rule for an unavailable model (abstain).

## 1. What we recomputed

### Decision of the first table (`td3/decision.md` §3 and §4)

| Line | Calls / question (USD) | Wrong | No answer | Errors + abstentions (USD) | Total / question: B | Total / question: A recomputed | Match |
|---|---:|---|---|---:|---:|---:|---|
| L1 `gpt-oss-20b` alone | 0.000200773 | 2 of 20 | 0 of 20 | 10 | 10.000200773 | 10.000200773 | yes |
| L2 `gpt-oss-120b` alone | 0.000377358 | 0 of 20 | 0 of 20 | 0 | 0.000377358 | 0.000377358 | yes |
| L6 routing rule | 0.000306844 | 0 of 20 | 0 of 20 | 0 | 0.000306844 | 0.000306844 | yes |
| L4 2-of-3 TD 2 | N/A | 2 of 20 | 4 of 20 | 12.50 | N/A | N/A | yes |
| L5 2-of-3 of the day | N/A | 0 of 20 | 0 of 20 | 0 | N/A | N/A | yes |
| L7 3-of-5 | N/A | 1 of 20 | 6 of 20 | 8.75 | N/A | N/A | yes |
| L3 day model alone | N/A | 2 of 20 | 0 of 20 | 10 | N/A | N/A | yes |

- **Recommendation**: L6 has the lowest total that can be computed (0.000306844 USD per question), so **the recommendation follows from the figures**. L5 does not beat it: the known part of L5 alone, 0.01156262 / 20 = 0.000578131 USD per question, is already above L6.
- **The other figures of §4**, also recomputed:
  - L2 − L6 = 0.000070514 USD per question.
  - Tipping point L1/L6: E* = 0.000106071 / (2/20) = 0.00106071 USD.
  - The price factor for `gpt-oss-20b` is 1.9175, i.e. the cost of `gpt-oss-120b` on the 10 questions without age divided by the cost of `gpt-oss-20b` on the same calls.
  - All of them match.
- **Sources** that §4 cites, checked by opening them:
  - `td3/day-prices.csv` line 7 says "none: no endpoint serves this model".
  - The boundary fixture (born 2000-06-15, expected 110 cents) and the partition invariant are in `td2/B-consensus/td2-wrong-consensus-run.txt`, lines 78–90.

### Modified case (`td3/modified-case.md`, `td3/modified-case-table.csv`)

We recomputed the seven lines from the traces, and B's values match ours on every line:
- right, wrong and no answer;
- attempts, access failures, known usage attempts, costed attempts and coverage;
- input and output tokens, known subtotal and cost per question.

| Line | Right / wrong / no answer | Attempts / failures | Coverage | Total / question (USD) |
|---|---|---|---|---:|
| L1 | 18 / 2 / 0 | 22 / 2 | 20/20 | 10.000200773 |
| L2 | 0 / 0 / 20 | 20 / 20 | 0/0 | 12.5 |
| L3 | 18 / 2 / 0 | 20 / 0 | 0/20 | N/A |
| L4 | 10 / 2 / 8 | 65 / 26 | 19/39 | N/A (errors + abstentions 15) |
| L5 | 16 / 0 / 4 | 62 / 22 | 20/40 | N/A (errors + abstentions 2.50) |
| L6 | 10 / 0 / 10 | 21 / 11 | 10/10 | 6.250076854 |
| L7 | 11 / 1 / 8 | 107 / 28 | 39/79 | N/A (errors + abstentions 10) |

- The recommendation stays L6, and its cost per question matches.
- The cost of the withdrawal is 6.250076854 − 0.000306844 = **6.24977001 USD per question** (B writes 6.24977). It matches.
- The threshold "L1 becomes cheaper than L6 if A > 20 USD" matches: 20.000247838 USD.
- The checks of the modified-case page all hold:
  - on each line, right + wrong + no answer = 20;
  - the cost per question is divided by 20;
  - the 404 calls are counted in attempts and in access failures, and are left out of known usage;
  - the lines with a model that has no price keep N/A, their coverage and their known subtotal.

## 2. What we found

1. **No error of figure** in the decision or in the modified table. Every number we recomputed is equal to B's.
2. **Convention, L2 in the modified case:** B writes `known_subtotal_usd_ex_tax` = 0, while pair A's helper prints N/A when no call is costed. B's 0 is consistent: the 20 calls are all refused (HTTP 404), so the total is complete and its value is 0, proved by the status. **B's value is kept.** Pair A's convention of N/A only applies when answered calls cannot be costed, as on L3.
3. **The `nature` column** of `modified-case-table.csv` holds values such as `modified case` and `real + modified case`, which are outside the list of the assignment (real, replay, real + replay). The label is accurate: the 404 calls are derived from our traces, not observed, and the `limitations` column says so. We keep it and note it here so that the marker reads it as deliberate.
4. **A dependency of `decision.md`:** §4 cites the tipping point and the interval of `td3/analysis.md`. In that file, the sentence on our use case is still a placeholder ("_[use case and E from pair B …]_"). We passed this to pair C; the item belongs to review B and C.
5. **Who did Step 5:** the assignment gives the new table to pair A. Pair B built it, in `td3/decision_b.py`, and this review is pair A's check of it. `reports/td3.md` must say so in the contributions.

## 3. What was fixed

- Nothing in B's files: no figure needed a correction.
- Points 2 and 3 are conventions, written here and kept as they are.
- Point 4 is passed to pair C for `td3/analysis.md`. **Fixed** after the review: pair B filled the placeholder (`td3/review-B.md`, section 3). The sentence now reads "internal dashboard of the sales team, E = 100 USD … about 94,000 × E*, so our routing rule (L6) applies", and pair A checked it: 100 / 0.00106071 = 94,276.
