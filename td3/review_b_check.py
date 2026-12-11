#!/usr/bin/env python3
"""Review B (pair B: Jean-Walter, Noé): independent recomputation of pair C's figures (td3/analysis.md).

    python td3/review_b_check.py        # from the repository root; no network, no key

Independent of td3/analysis_c.py:
    - costs are read from pair A's per-call file td3/cost-per-call-td3.csv (one priced line per call),
      not recomputed from td1/traces-td1.csv with prices typed in the code;
    - the questions with age are the ones pair A's routing (choose() of kit/atelier-routage.py) sent to
      gpt-oss-120b on line L6, not a list typed by hand;
    - exact arithmetic (Decimal), the Wilson bound written from its formula with z = 1.96.
It also checks the two inputs that analysis_c.py types by hand (prices, AGE set) against the repository,
and adds the tipping points of the modified case (td3/modified-case-table.csv).
"""
import csv
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40
HERE = Path(__file__).resolve().parent
CALLS = HERE / "cost-per-call-td3.csv"
PRICES = HERE / "day-prices.csv"
MODIFIED = HERE / "modified-case-table.csv"
N = 20
E_B, A_B = Decimal("100"), Decimal("12.50")          # pair B's use case, td3/decision.md §2

# what td3/analysis.md states (the figures under review)
C_STATED = {"E*": Decimal("0.00106071"), "f": Decimal("1.9175"), "in": Decimal("0.3260"), "out": Decimal("0.6903"),
            "L2-L6": Decimal("0.000070514"), "w0": Decimal("0.161"), "w2lo": Decimal("0.028"),
            "w2hi": Decimal("0.301"), "E_both": Decimal("0.00076")}
C_AGE = {"C02", "C08", "C09", "C10", "C11", "C15", "C16", "C17", "C18", "C19"}   # typed in analysis_c.py
C_PRICE = {"openai/gpt-oss-120b": (Decimal("0.33"), Decimal("0.71")),
           "openai/gpt-oss-20b": (Decimal("0.17"), Decimal("0.36"))}           # typed in analysis_c.py

rows = list(csv.DictReader(CALLS.open(encoding="utf-8")))


def cost(line, model=None, cases=None):
    total = Decimal(0)
    for r in rows:
        if r["configuration"].startswith(line + " ") and (model is None or r["model_id"] == model) \
                and (cases is None or r["case_id"] in cases):
            v = r["calculated_api_equivalent_usd_ex_tax"]
            assert v != "N/A", r
            total += Decimal(v)
    return total


def wilson(x, n=N, z=Decimal("1.96")):
    p = Decimal(x) / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * (p * (1 - p) / n + z * z / (4 * n * n)).sqrt() / d
    return max(Decimal(0), centre - half), centre + half


def show(label, mine, stated, places):
    q = Decimal(1).scaleb(-places)
    ok = mine.quantize(q) == stated.quantize(q)
    print(f"  {label:58} recomputed {mine:.10f}   C: {stated}   {'OK' if ok else 'DIFFERENT'}")
    return ok


ok = True
print("1. Inputs typed by hand in analysis_c.py")
prices = {r["model_id"]: (r["input_usd_per_million"], r["output_usd_per_million"], r["price_date"])
          for r in csv.DictReader(PRICES.open(encoding="utf-8"))}
for m, (pi, po) in C_PRICE.items():
    same = (Decimal(prices[m][0]), Decimal(prices[m][1])) == (pi, po)
    ok &= same
    print(f"  price {m}: C {pi}/{po}, day-prices.csv {prices[m][0]}/{prices[m][1]} ({prices[m][2]}) -> "
          f"{'same' if same else 'DIFFERENT'}")
age = {r["case_id"] for r in rows if r["configuration"].startswith("L6 ") and r["model_id"] == "openai/gpt-oss-120b"}
no_age = {r["case_id"] for r in rows if r["configuration"].startswith("L6 ") and r["model_id"] == "openai/gpt-oss-20b"}
ok &= age == C_AGE and len(age | no_age) == N
print(f"  AGE set: C {sorted(C_AGE)}; routed to gpt-oss-120b by choose() in A's L6: {sorted(age)} -> "
      f"{'same' if age == C_AGE else 'DIFFERENT'}")

print("\n2. Tipping point L1 / L6 (cost of an error)")
l1, l2, l6 = (cost(x) / N for x in ("L1", "L2", "L6"))
extra = l6 - l1
e_star = extra / (Decimal(2 - 0) / N)                 # L1 2 of 20 wrong, L6 0 of 20, no abstention on either
print(f"  L1 {l1} | L2 {l2} | L6 {l6} USD per question; L6 - L1 = {extra}")
ok &= show("E* = (L6 - L1) / (2/20)", e_star, C_STATED["E*"], 8)
print(f"  check: at E*, L1 total {l1 + Decimal(2) / N * e_star} = L6 total {l6}")
print(f"  our use case: E = {E_B} USD, i.e. {E_B / e_star:,.0f} x E* -> L6")

print("\n3. Tipping point L2 / L6 (price of gpt-oss-20b x f)")
ok &= show("L2 - L6 per question", l2 - l6, C_STATED["L2-L6"], 9)
big_no_age = cost("L2", "openai/gpt-oss-120b", no_age)      # what L2 pays on the questions L6 gives to 20b
small_no_age = cost("L6", "openai/gpt-oss-20b", no_age)     # what L6 pays for them today
f = big_no_age / small_no_age
ok &= show("f = cost of 120b on no-age / cost of 20b on no-age", f, C_STATED["f"], 4)
ok &= show("input price at f (USD per million)", Decimal(prices["openai/gpt-oss-20b"][0]) * f, C_STATED["in"], 4)
ok &= show("output price at f (USD per million)", Decimal(prices["openai/gpt-oss-20b"][1]) * f, C_STATED["out"], 4)
l6_at_f = (cost("L6", "openai/gpt-oss-120b", age) + small_no_age * f) / N
print(f"  check: L6 with 20b prices x f = {l6_at_f.normalize()} = L2 {l2}")

print("\n4. Wilson 95 % intervals (n = 20, z = 1.96)")
lo0, hi0 = wilson(0)
lo2, hi2 = wilson(2)
print(f"  0 of 20: {lo0:.4f} to {hi0:.4f}   (closed form for x = 0: z^2/(n+z^2) = {Decimal('3.8416') / Decimal('23.8416'):.4f})")
print(f"  2 of 20: {lo2:.4f} to {hi2:.4f}")
ok &= show("upper bound, 0 of 20", hi0, C_STATED["w0"], 3)
ok &= show("lower bound, 2 of 20", lo2, C_STATED["w2lo"], 3)
ok &= show("upper bound, 2 of 20", hi2, C_STATED["w2hi"], 3)
e_both = extra / (hi2 - hi0)
ok &= show("both at upper bound: L6 cheaper when E >", e_both, C_STATED["E_both"], 5)
print(f"  L6 at upper bound, L1 at observed 10 %: L6 - L1 = {extra} + ({hi0:.4f} - 0.1) x E > 0 for every E >= 0"
      f" -> L1 cheaper, as C writes")
print(f"  with our E = {E_B}: errors of L6 at its upper bound = {hi0 * E_B:.2f} USD per question (L1 observed: 10)")

print("\n5. Added by review B: tipping points of the modified case (gpt-oss-120b withdrawn)")
mod = {r["configuration"].split()[0]: r for r in csv.DictReader(MODIFIED.open(encoding="utf-8"))}
m1 = Decimal(mod["L1"]["api_equivalent_per_question_usd_ex_tax"])
m6 = Decimal(mod["L6"]["api_equivalent_per_question_usd_ex_tax"])
w1, n6 = int(mod["L1"]["incorrect"]), int(mod["L6"]["abstentions"])
a_star = (Decimal(w1) / N * E_B + m1 - m6) / (Decimal(n6) / N)
e_star_mod = (Decimal(n6) / N * A_B + m6 - m1) / (Decimal(w1) / N)
print(f"  L1 {w1} of 20 wrong, L6 {n6} of 20 no answer; calls L1 {m1}, L6 {m6}")
print(f"  with E = {E_B}: L1 cheaper than modified L6 when A > {a_star:.9f} USD (ours: {A_B})")
print(f"  with A = {A_B}: L1 cheaper than modified L6 when E < {e_star_mod:.9f} USD (ours: {E_B})")

print("\nALL C FIGURES REPRODUCED" if ok else "\nAT LEAST ONE DIFFERENCE")
