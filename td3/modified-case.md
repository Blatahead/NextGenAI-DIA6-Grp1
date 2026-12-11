# TD 3, step 5: modified case (pair B: Jean-Walter, Noé)

**Fact of the day** (`td3/modified-case-en.md`): the provider withdrew `openai/gpt-oss-120b`. Every call is refused before any answer (HTTP 404, no value, no token counter). Prices and other models unchanged. Our sub-group did not replace this model in TD 1: the withdrawn model is the one of line 2.

Every figure below is printed by `python td3/decision_b.py` (section 5 and 6 of [`decision-b-output.txt`](decision-b-output.txt)). The first table [`configuration-table-td3.csv`](configuration-table-td3.csv) is kept as it is; the new one is [`modified-case-table.csv`](modified-case-table.csv) (same columns).

## 1. The new table

How the fact is applied (no network call, from our traces):

- every call of `gpt-oss-120b` becomes **one refused call per question**: HTTP 404, no value, no token, cost 0; it stays in `attempts`, goes into `access_failures`, not into `known_usage_attempts`;
- quorums keep n and k; the withdrawn member stays in n and does not vote;
- routing: the rule keeps its text. A question with age is sent to `gpt-oss-120b` (404), then `choose()` is asked again with both `gpt-oss-120b` routes (free and on-demand) unavailable. Our rule says for age: "No free substitute is validated … wait, pay `gpt-oss-120b` on-demand, or abstain". No reset is known and the on-demand route is the same withdrawn model, so the rule **abstains**: no answer today. Counted: the refused call only.

| Line | Right | Wrong | No answer | Attempts | Access failures | Coverage | Calls / question (USD) | Known subtotal (USD) |
|---|---|---|---|---:|---:|---|---:|---:|
| L1 `gpt-oss-20b` alone | 18 of 20 | 2 of 20 | 0 of 20 | 22 | 2 | 20/20 | 0.000200773 | 0.00401546 |
| L2 `gpt-oss-120b` alone | 0 of 20 | 0 of 20 | 20 of 20 | 20 | 20 | 0/0 | 0 | 0 |
| L3 day model alone | 18 of 20 | 2 of 20 | 0 of 20 | 20 | 0 | 0/20 | N/A | N/A |
| L4 2-of-3 quorum of TD 2 | 10 of 20 | 2 of 20 | 8 of 20 | 65 | 26 | 19/39 | N/A | 0.0198096 |
| L5 2-of-3 quorum of the day | 16 of 20 | 0 of 20 | 4 of 20 | 62 | 22 | 20/40 | N/A | 0.00401546 |
| L6 routing rule of TD 2 | 10 of 20 | 0 of 20 | 10 of 20 | 21 | 11 | 10/10 | 0.000076854 | 0.00153708 |
| L7 3-of-5 quorum of TD 2 | 11 of 20 | 1 of 20 | 8 of 20 | 107 | 28 | 39/79 | N/A | 0.02382506 |

Checks: on each line right + wrong + no answer = 20 (asserted by the script); the cost per question is divided by 20; lines with `north-mini`, `dots` or the day model keep N/A, their coverage and their known subtotal.

## 2. The new decision

Same use case (internal dashboard of the sales team), same **E = 100 USD** per error and **A = 12.50 USD** per abstention (`td3/decision.md` §2).

| Line | Calls / question | Errors + abstentions | **Total / question (USD)** |
|---|---:|---:|---:|
| L6 routing rule of TD 2 | 0.000076854 | 0 + 10/20 × 12.50 = 6.25 | **6.250076854** |
| L1 `gpt-oss-20b` alone | 0.000200773 | 2/20 × 100 + 0 = 10 | **10.000200773** |
| L2 `gpt-oss-120b` alone | 0 | 0 + 20/20 × 12.50 = 12.50 | **12.5** |
| L5 2-of-3 quorum of the day | N/A | 0 + 4/20 × 12.50 = 2.50 | **N/A** |
| L4 2-of-3 quorum of TD 2 | N/A | 2/20 × 100 + 8/20 × 12.50 = 15 | **N/A** |
| L7 3-of-5 quorum of TD 2 | N/A | 1/20 × 100 + 8/20 × 12.50 = 10 | **N/A** |
| L3 day model alone | N/A | 2/20 × 100 + 0 = 10 | **N/A** |

**Recommendation: L6 stays, its text unchanged**: `gpt-oss-20b` on questions without age, and on questions with age the rule abstains and the question goes to the analyst. 6.250076854 USD per question.

**Its check**: the same as in `decision.md` §4 — read-only execution in the sandbox and integer check on the figures of `gpt-oss-20b`; every age question is now an abstention handled by a person, so no model figure on age reaches the dashboard. The fixture and invariant checks stay in place for the day the age route comes back.

Why not the others:

- **L1** answers every age question, but 2 of its 10 age answers are wrong (C02, C11): 10 USD per question in errors, more than the 6.25 USD of abstentions of L6. With E / A = 8, a wrong figure costs more than a question handed to the analyst.
- **L5** has the best known part (2.50 USD), but its total is N/A and, above all, **the day model cannot be called**: "no endpoint serves this model" (`td3/day-prices.csv`, line 7). Its 16 of 20 come from a replay. It is not a configuration we can deploy today.
- **L4, L7**: their wrong consensus on C10 survives the withdrawal (`north-mini`, `qwen`, `dots` all return 119410), and L4 is also wrong on C09.

## 3. The difference, line by line

| Line | What changes (first table → modified table) | Why |
|---|---|---|
| **L1** `gpt-oss-20b` alone | **Nothing.** 18 / 2 / 0, 22 attempts, 2 failures (the HTTP 429 of TD 1), 0.000200773 per question. | The line never calls `gpt-oss-120b`. |
| **L2** `gpt-oss-120b` alone | Access failures 0 → 20; known usage attempts 20 → 0; coverage 20/20 → 0/0; right 20 → 0; no answer 0 → 20; cost 0.00754716 → 0 (0.000377358 → 0 per question). Attempts stay 20. | Each of the 20 questions is one refused call (HTTP 404), no token, cost 0. |
| **L3** day model alone | **Nothing.** | The line never calls `gpt-oss-120b`. |
| **L4** 2-of-3 TD 2 | Access failures 6 → 26; known usage 59 → 39; coverage 39/59 → 19/39; right 14 → 10; no answer 4 → 8; wrong stays 2; known subtotal 0.02735676 → 0.0198096. | Only `north-mini` and `qwen` vote: an answer needs both to agree. Lost: C02, C08, C11, C16 (they disagree, or one has no value). C09 and C10 stay wrong (they agree on 0 and 119410). Cost: the 20 priced calls of `120b` leave the subtotal. |
| **L5** 2-of-3 of the day | Access failures 2 → 22; known usage 60 → 40; coverage 40/60 → 20/40; right 20 → 16; no answer 0 → 4; wrong stays 0; known subtotal 0.01156262 → 0.00401546 (only `20b` remains priced). | `20b` and the day model must agree: they disagree where one of them was wrong — C02, C11 (`20b`), C18, C19 (day model). Their errors are on different questions, so no wrong consensus appears. |
| **L6** routing rule | Attempts stay 21; access failures 1 → 11; known usage 20 → 10; coverage 20/20 → 10/10; right 20 → 10; no answer 0 → 10; cost 0.00613688 → 0.00153708 (0.000306844 → 0.000076854 per question). | The 10 questions without age still go to `20b` (all right). The 10 age questions (C02, C08–C11, C15–C19) get the 404 and the rule abstains: no other route is validated for age. Cheaper in calls, because nothing answers on age. |
| **L7** 3-of-5 (optional) | Access failures 8 → 28; known usage 99 → 79; coverage 59/99 → 39/79; right 13 → 11; no answer 6 → 8; wrong stays 1 (C10); known subtotal 0.03137222 → 0.02382506. | 3 votes are now needed among 4 members. Lost: C09 and C16 (only 2 left agreeing); C08 still has 3 votes. |

**Does the recommendation change?** The configuration does not: L6 stays the cheapest line we can actually run. What it delivers changes: half of the questions (all the age questions) now go to a person.

**What the withdrawal costs** for our use case:

    6.250076854 (L6, modified) − 0.000306844 (L6, first table) = 6.24977 USD per question

Almost all of it is the cost of the 10 abstentions (6.25 USD); the calls are 0.00023 USD cheaper. Over the 20 questions of the batch: 124.995 USD. This is the price of having **only one model validated on age**: our TD 2 rule already wrote "No free substitute is validated" for that family.

## 4. Limits

- Same as `decision.md`: twenty questions, one run per cell, E and A are assumptions of the sub-group.
- The refused calls are derived from our TD 1 traces (one 404 per question), not observed: we did not call the API today.
- L5 and L3 rest on replayed lines of a model that has no endpoint on 2026-12-02.
- The 6.25 USD of abstentions assumes an analyst is available within the week; if not, an abstention costs more and L1 gets closer (L1 becomes cheaper than L6 if A > 20 USD: 10/20 × A > 2/20 × 100). The other way round, with A = 12.50 USD, L1 becomes cheaper if E < 62.50 USD (`td3/review-B.md`, point 5): the margin of the decision is now small.
