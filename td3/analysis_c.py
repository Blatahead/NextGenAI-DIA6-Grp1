#!/usr/bin/env python3
"""TD 3, pair C: prints every figure of td3/analysis.md.

Run from the root of the repository:  python td3/analysis_c.py
Reads td1/traces-td1.csv only. No network call.
"""
import csv
import math
from pathlib import Path

TRACES = Path(__file__).resolve().parent.parent / "td1" / "traces-td1.csv"

BIG, SMALL = "openai/gpt-oss-120b", "openai/gpt-oss-20b"
# USD per million tokens (input, output). Data of the day, day-prices.csv,
# Groq Developer route, price_date 2026-12-02.
PRICE = {BIG: (0.33, 0.71), SMALL: (0.17, 0.36)}
AGE = {"C02", "C08", "C09", "C10", "C11", "C15", "C16", "C17", "C18", "C19"}

rows = list(csv.DictReader(TRACES.open(encoding="utf-8-sig")))
CASES = {r["case_id"] for r in rows}


def usd(model, cases):
    """Cost of every call of `model` on `cases` that returned token counters."""
    pi, po = PRICE[model]
    return sum(int(r["tokens_prompt"]) * pi + int(r["tokens_completion"]) * po
               for r in rows
               if r["model_requested"] == model and r["case_id"] in cases and r["tokens_prompt"]) / 1e6


def outcomes(model, cases):
    """(correct, wrong, no answer), from the last attempt of each question."""
    last = {r["case_id"]: r["verdict"] for r in rows if r["model_requested"] == model and r["case_id"] in cases}
    right = sum(v == "correct" for v in last.values())
    wrong = sum(v == "incorrect" for v in last.values())
    return right, wrong, len(cases) - right - wrong


CONFIGS = {
    "L1 gpt-oss-20b alone": [(SMALL, CASES)],
    "L2 gpt-oss-120b alone": [(BIG, CASES)],
    "L6 routing rule": [(SMALL, CASES - AGE), (BIG, AGE)],
}


def wilson(x, n=20, z=1.96):
    p = x / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), centre + half


cost, wrong = {}, {}
for name, parts in CONFIGS.items():
    cost[name] = sum(usd(m, c) for m, c in parts) / 20
    right, bad, none = (sum(x) for x in zip(*(outcomes(m, c) for m, c in parts)))
    wrong[name] = bad
    print(f"{name:24} cost/question {cost[name]:.9f} USD | correct {right} of 20, wrong {bad} of 20, no answer {none} of 20")

l1, l2, l6 = CONFIGS

extra = cost[l6] - cost[l1]
avoided = (wrong[l1] - wrong[l6]) / 20
tip = extra / avoided
print(f"\nTipping point L1/L6: extra cost {extra:.9f}, errors avoided {wrong[l1] - wrong[l6]} of 20, E* = {tip:.8f} USD")

small_part = usd(SMALL, CASES - AGE)
big_part = usd(BIG, AGE)
factor = (usd(BIG, CASES) - big_part) / small_part
print(f"L2 minus L6 per question: {cost[l2] - cost[l6]:.9f} USD (both {wrong[l2]} wrong of 20)")
print(f"Tipping point L2/L6: gpt-oss-20b price x {factor:.4f}, "
      f"i.e. input {PRICE[SMALL][0] * factor:.4f} and output {PRICE[SMALL][1] * factor:.4f} USD per million")

print()
for x in (wrong[l6], wrong[l1]):
    low, high = wilson(x)
    print(f"Wilson 95 %, {x} of 20: {low:.1%} to {high:.1%}")
up6, up1 = wilson(wrong[l6])[1], wilson(wrong[l1])[1]
print(f"Error cost per question of L6 at its upper bound: {up6:.4f} x E")
print(f"Both at upper bound, L6 stays cheaper than L1 when E > {extra / (up1 - up6):.8f} USD")
