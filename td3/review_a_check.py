#!/usr/bin/env python3
"""TD 3, Step 4: pair A recomputes the decision of pair B (td3/decision.md, td3/modified-case.md).

    python td3/review_a_check.py        # from the repository root (works from any folder)

Independent of td3/decision_b.py: it reuses only pair A's own functions (td3/build_table_td3.py)
and B's three inputs that are not figures of a table: E = 100 USD per error, A = 12.50 USD per
abstention (td3/decision.md, section 2), and the way B applies the withdrawal to the routing rule
(an age question is sent to gpt-oss-120b, refused with HTTP 404, and the rule abstains).
It prints the recomputed figures; nothing is written. No network, no key.
"""
import copy
import importlib.util
import json
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build_table_td3", HERE / "build_table_td3.py")
bt = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = bt
spec.loader.exec_module(bt)

E = Decimal(100)       # cost of one error, td3/decision.md section 2 (assumption of the sub-group)
A = Decimal("12.5")    # cost of one abstention, same source


def lines(calls, reference, types, prices, withdrawn):
    out = {}
    for name, panel, threshold, plan, limits in bt.configurations(calls, reference, types):
        if withdrawn and name.startswith("L6"):
            for p in plan.values():          # age question -> gpt-oss-120b refused -> the rule abstains
                if p["members"] == [bt.M120]:
                    p["result"] = "no answer"
        line, _ = bt.build_line(name, panel, threshold, plan, calls, prices, limits)
        out[name.split()[0]] = line
    return out


def totals(line):
    part = Decimal(line["incorrect"]) / 20 * E + Decimal(line["abstentions"]) / 20 * A
    per_q = line["api_equivalent_per_question_usd_ex_tax"]
    return part, (None if per_q == "N/A" else Decimal(per_q) + part)


def show(title, table):
    print(title)
    print(f"{'line':4} {'R':>3} {'W':>3} {'NA':>3} {'att':>4} {'fail':>4} {'known':>5} {'cov':>6} "
          f"{'subtotal':>11} {'calls/q':>12} {'err+abs':>8} {'total/q':>14}")
    for key, line in table.items():
        part, total = totals(line)
        print(f"{key:4} {line['correct']:>3} {line['incorrect']:>3} {line['abstentions']:>3} {line['attempts']:>4} "
              f"{line['access_failures']:>4} {line['known_usage_attempts']:>5} {line['coverage']:>6} "
              f"{line['known_subtotal_usd_ex_tax']:>11} {line['api_equivalent_per_question_usd_ex_tax']:>12} "
              f"{bt.fmt(part):>8} {bt.fmt(total):>14}")


def main():
    calls = bt.load_calls()
    prices = bt.load_prices()
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in bt.read_csv(bt.REFERENCE)}
    types = {q["id"]: q["type"] for q in json.loads(bt.QUESTIONS.read_text(encoding="utf-8"))["questions"]}

    first = lines(calls, reference, types, prices, withdrawn=False)
    show("== First table (prices of 2026-12-02), E = 100, A = 12.50", first)

    modified_calls = copy.deepcopy(calls)
    for c in modified_calls:                 # the fact of the day: gpt-oss-120b withdrawn, HTTP 404
        if c["model_requested"] == "openai/gpt-oss-120b":
            c.update(http_status="404", tokens_prompt="", tokens_completion="", tokens_reasoning="",
                     value="", verdict="not_executed")
    modified = lines(modified_calls, reference, types, prices, withdrawn=True)
    show("\n== Modified case (gpt-oss-120b withdrawn)", modified)

    t_first, t_mod = totals(first["L6"])[1], totals(modified["L6"])[1]
    print()
    extra = Decimal(first["L6"]["api_equivalent_per_question_usd_ex_tax"]) - \
        Decimal(first["L1"]["api_equivalent_per_question_usd_ex_tax"])
    print(f"Tipping point L1/L6, cost of an error: E* = {bt.fmt(extra)} / (2/20) = {bt.fmt(extra / (Decimal(2) / 20))} USD")
    print(f"Cost of the withdrawal for the recommended L6: {bt.fmt(t_mod)} - {bt.fmt(t_first)} = "
          f"{bt.fmt(t_mod - t_first)} USD per question")
    calls_gap = Decimal(modified["L1"]["api_equivalent_per_question_usd_ex_tax"]) - \
        Decimal(modified["L6"]["api_equivalent_per_question_usd_ex_tax"])
    a_star = (Decimal(2) / 20 * E + calls_gap) / (Decimal(10) / 20)
    print(f"Modified case, L1 cheaper than L6 when A > {bt.fmt(a_star)} USD")


if __name__ == "__main__":
    main()
