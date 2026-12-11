---
marp: true
paginate: true
size: 16:9
style: |
  section { font-size: 19px; }
  table { font-size: 15px; }
  h1 { font-size: 30px; }
---

# 1 · Who answers what: 6 models × 20 questions

| | C01 | C02 | C03–C07 | C08 | C09 | C10 | C11 | C12–C14 | C15 | C16 | C17 | C18 | C19 | C20 | Right |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `gpt-oss-120b` (Groq) | R | R | R | R | R | R | R | R | R | R | R | R | R | R | **20 of 20** |
| `gpt-oss-20b` (Groq) | R | **W** | R | R | R | R | **W** | R | R | R | R | R | R | R | 18 of 20 |
| `qwen3.8-27b` (Groq) | R | R | R | R | **W** | **W** | R | R | **W** | **W** | **W** | – | – | R | 13 of 20 |
| `north-mini-code:free` | R | – | R | **W** | **W** | **W** | **W** | R | **W** | R | **W** | **W** | **W** | R | 11 of 20 |
| `dots-3-note-preview:free` | R | **W** | R | R | R | **W** | **W** | R | **W** | **W** | – | **W** | **W** | R | 12 of 20 |
| **day model** `ling-3.0-flash-sante:free` (replay) | R | R | R | R | R | R | R | R | R | R | R | **W** | **W** | R | 18 of 20 |

R right · **W** wrong value · – no value (invalid SQL or no answer). Last attempt of each cell, `td1/traces-td1.csv`, `td3/traces-day-model.csv`.

**Cause of the failures: age.** All 28 failures (20b 2, qwen 7, north 9, dots 8, day model 2) are on the 10 questions with an age filter (C02, C08–C11, C15–C19). The 10 questions without age: 6 of 6 models right on each.

**Dated price of each paid route** (`td3/day-prices.csv`, USD ex tax per million tokens in / out):

| Route | 2026-12-02 (today) | Kit, 2026-10-05 |
|---|---|---|
| `gpt-oss-120b`, Groq Developer | **0.33 / 0.71** | 0.15 / 0.60 |
| `gpt-oss-20b`, Groq Developer | **0.17 / 0.36** | 0.075 / 0.30 |
| `qwen3.8-27b`, Groq Developer | 0.80 / 4.00 (unchanged) | 0.80 / 4.00 |
| `north-mini`, `dots`, day model | **N/A**: no paid route of the same model (day model: no endpoint at all) | N/A |

---

# 2 · What the vote decides, with and without the day model

| Panel (k = 2 of n = 3) | Right | Wrong | No answer |
|---|---|---|---|
| L4 · TD 2: `120b`, `north-mini`, `qwen` | 14 of 20 | **2 of 20**: C09 (0), C10 (119410) | 4 of 20: C15, C17, C18, C19 |
| L5 · day: `120b`, `20b`, **day model** | **20 of 20** | 0 of 20 | 0 of 20 |
| L7 · 3-of-5, the five TD 1 models | 13 of 20 | 1 of 20: C10 (119410) | 6 of 20: C02, C11, C15, C17, C18, C19 |

`vote_k_sur_n` of TD 2; a member with no value stays in n and does not vote. Abstentions = no value reaches k votes.

**The wrong consensus of C10** (age at the time of the order, reference 558980 cents): `north-mini`, `qwen` and `dots` all return **119410**. Same logical error written three ways ("difference of the years"): 59 of 73 order lines missed, 439570 cents. It wins the 2-of-3 **and** the 3-of-5. With the day model the panel is right (558980, 3 votes) — because the day model happens to be right on C10, not because voting fixes age.

**What would have detected it** (no vote, no reference value, `td2/B-consensus/`):
- **boundary fixture**: one invented customer born 2000-06-15, expected 110 cents by construction → the three agreeing queries give 10;
- **partition invariant**: the age filter summed over ages 0–130 must equal all orders (2826250) → the shared filter gives 907310.

---

# 3 · Decision: internal sales dashboard

**Recommended: L6, our TD 2 routing rule** — `gpt-oss-20b` without age, `gpt-oss-120b` with age — **+ check**: read-only sandbox execution, integer check, and on every age question the fixture + invariant above; failure → abstention to the analyst.

**Cost of an error E = 100 USD** (2 analyst hours to trace and correct) · **abstention A = 12.50 USD** (15 min of hand-written SQL). Assumptions of the sub-group, 50 USD per analyst hour, not measured.

| Per question (USD) | Real spend | API equivalent (prices 2026-12-02) | + errors / abstentions | Total |
|---|---|---|---|---|
| **L6 routing rule** | **0** (Groq Free) | **0.000306844** | 0 of 20 wrong, 0 of 20 no answer | **0.000306844** |
| L2 `120b` alone | 0 | 0.000377358 | 0, 0 | 0.000377358 |
| L1 `20b` alone | 0 | 0.000200773 | 2 of 20 wrong → 10 | 10.000200773 |
| L5 quorum of the day | 0 | N/A (known ≥ 0.000578) | 0, 0 | N/A — day model has no endpoint |

**Tipping points** (pair C): L1 beats L6 only if E < **0.00106 USD**; L2 beats L6 if the price of `20b` is × **1.92**.
**Interval** (pair C, Wilson 95 %, n = 20): L6 wrong 0 of 20 → **0 % to 16.1 %**; L1 2 of 20 → 2.8 % to 30.1 %. At the upper bound of L6, L1 would be cheaper: the check is what holds the decision.

**If `gpt-oss-120b` is withdrawn** (step 5): L6 abstains on the 10 age questions → 6.25 USD per question; the withdrawal costs **6.25 USD per question**.

**Not covered**: 20 questions, one run, not real traffic; rule written and tested on the same questions; day model replayed; E and A assumed; API-equivalent costs, not money spent; a customer figure or a payment would need a quorum or a deterministic check (reference query + human review).
