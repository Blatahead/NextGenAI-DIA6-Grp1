# TD 3, step 3: analysis (pair C: Emma and Bart)

Every figure below is printed by `python td3/analysis_c.py` (from the root of the repository). Inputs: `td1/traces-td1.csv` and the prices of the day (`day-prices.csv`, 2026-12-02, Groq Developer: gpt-oss-120b 0.33 / 0.71, gpt-oss-20b 0.17 / 0.36 USD per million input / output tokens).

## 1. Formulas

Total cost per question of a configuration:

    T = C + (wrong / 20) x E + (no answer / 20) x A

C = cost of the calls per question, E = cost of one error, A = cost of one abstention.

| Configuration | C (USD per question) | Wrong | No answer |
|---|---:|---:|---:|
| L1: `gpt-oss-20b` alone | 0.000200773 | 2 of 20 | 0 of 20 |
| L2: `gpt-oss-120b` alone | 0.000377358 | 0 of 20 | 0 of 20 |
| L6: our routing rule (`gpt-oss-20b` without age, `gpt-oss-120b` with age) | 0.000306844 | 0 of 20 | 0 of 20 |

## 2. Tipping point

### L1 against L6: the cost of an error moves

L6 costs 0.000306844 - 0.000200773 = 0.000106071 USD more per question and avoids 2 wrong answers out of 20. Neither has an abstention, so A cancels out.

    2 / 20 x E = 0.000106071   ->   E* = 0.00106071 USD

**Below about 0.0011 USD per error, `gpt-oss-20b` alone is cheaper. Above it, our routing rule is cheaper.**

Our use case (pair B, `td3/decision.md` §2): the internal dashboard of the sales team, E = 100 USD per error. It is far above the tipping point (about 94,000 × E*), so our routing rule (L6) applies.

### L2 against L6: the price moves

L2 and L6 both have 0 wrong answers out of 20 and no abstention, so the cost of an error cannot change the choice between them. The number that moves is the price of the calls. Today L6 is 0.000070514 USD per question cheaper, because it sends the 10 questions without age to `gpt-oss-20b`.

If the price of `gpt-oss-20b` is multiplied by f, and nothing else changes, the two costs are equal for **f = 1.9175**, that is 0.3260 USD per million input tokens and 0.6903 per million output tokens. Below that price the routing rule is cheaper; above it, `gpt-oss-120b` alone is cheaper.

## 3. Uncertainty

95 % Wilson interval (n = 20, z = 1.96) of the frequency of wrong answers:

| Configuration | Observed | 95 % interval |
|---|---|---|
| L6 (and L2) | 0 of 20 (0 %) | 0 % to 16.1 % |
| L1 | 2 of 20 (10 %) | 2.8 % to 30.1 % |

Reading the decision again at the upper bound:

- At 16.1 %, the errors of L6 would cost 0.161 x E per question, instead of 0.
- If L6 is at its upper bound while L1 stays at its observed 10 %, L1 is cheaper whatever E is. **In that case the recommendation does not hold.**
- If both are at their upper bound (16.1 % and 30.1 %), L6 stays cheaper when E is above 0.00076 USD.

**Conclusion:** the recommendation holds on the observed figures, but the two intervals overlap: twenty questions do not prove that the routing rule makes fewer errors than `gpt-oss-20b` alone. It must keep its check (see the decision) and be measured again on more questions.

## 4. Limits

- The twenty questions are not independent and are not drawn from real traffic.
- The reference values exist only on this test bench: in production a new question has no reference to compare with.
- Our routing rule was written from the results on these same twenty questions, then evaluated on them: its 0 of 20 is probably optimistic.
- The lines that use the day model are replayed from the supplied traces, not run by us.
- The costs are API-equivalent costs at the prices of 2026-12-02, not money we spent, and a price change moves the tipping points.
- Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.
