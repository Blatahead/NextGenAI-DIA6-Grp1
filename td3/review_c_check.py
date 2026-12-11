#!/usr/bin/env python3
"""TD 3, review C: pair C recomputes one cost line of pair A (line L4).

Run from the root of the repository:  python td3/review_c_check.py
Uses only the traces and the prices of the day, not pair A's script.
No network call.
"""
import csv
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PANEL = ("openai/gpt-oss-120b", "cohere/north-mini-code:free", "qwen/qwen3.8-27b")


def read(path):
    with open(ROOT / path, encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


prices = {r["model_id"]: (Decimal(r["input_usd_per_million"]), Decimal(r["output_usd_per_million"]))
          for r in read("td3/day-prices.csv") if r["input_usd_per_million"] != "N/A"}
calls = [r for r in read("td1/traces-td1.csv") if r["model_requested"] in PANEL]
answered = [r for r in calls if r["tokens_prompt"]]
costed = [r for r in answered if r["model_requested"] in prices]

subtotal = sum((int(r["tokens_prompt"]) * prices[r["model_requested"]][0]
                + int(r["tokens_completion"]) * prices[r["model_requested"]][1]) / Decimal(1_000_000)
               for r in costed)

mine = {
    "attempts": len(calls),
    "access_failures": len(calls) - len(answered),
    "known_usage_attempts": len(answered),
    "costed_attempts": len(costed),
    "input_tokens": sum(int(r["tokens_prompt"]) for r in answered),
    "output_tokens": sum(int(r["tokens_completion"]) for r in answered),
    "known_subtotal_usd_ex_tax": subtotal,
    "api_equivalent_usd_ex_tax": "N/A" if len(costed) < len(answered) else subtotal,
}

row = next(r for r in read("td3/configuration-table-td3.csv") if r["configuration"].startswith("L4"))
print(f"{'column':28} {'pair A':>14} {'pair C':>14}  match")
for key, value in mine.items():
    theirs = row[key]
    same = theirs == value if value == "N/A" else theirs != "N/A" and Decimal(theirs) == Decimal(value)
    print(f"{key:28} {theirs:>14} {str(value):>14}  {'yes' if same else 'NO'}")
print(f"\nKnown subtotal per question (divided by 20): {subtotal / 20:.9f} USD")
