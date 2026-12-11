#!/usr/bin/env python3
"""TD 3, Step 1 (pair A): configuration table at the prices of the day. No network, no key.

    python td3/build_table_td3.py        # from the repository root (works from any folder)

Inputs (read only):
    td1/traces-td1.csv          107 real calls of TD 1 (5 models x 20 questions, retries included)
    td3/traces-day-model.csv    20 replayed calls of the day model (as received on 11/12/2026)
    td1/reference-td1.csv       our reference values (read only AFTER each decision)
    td3/day-prices.csv          dated prices of the paid routes (as received on 11/12/2026)
    kit/questions-td1.json      question family of each case (for the routing rule)
    kit/skeleton-multi-llm-en.py   our vote_k_sur_n (TD 2)
    kit/atelier-routage.py         our routing rule as code (TD 2): RESOURCES and choose()

Outputs (written next to this file):
    configuration-table-td3.csv  one line per configuration, columns of the template
                                 kit/templates/configuration-comparison-en.csv (pack 2026-12-07)
                                 plus a `coverage` column
    cost-per-call-td3.csv        one line per call of each configuration, columns of the template
                                 kit/templates/cost-calculation-en.csv: the table totals are the
                                 sums of these lines

Rules applied (assignment TD 3, Step 1; methode-cout-en):
    - one call = (input tokens x input price + output tokens x output price) / 1,000,000, USD ex tax;
      output tokens counted once (tokens_completion; on Groq the reasoning tokens are inside it);
    - a call refused before any answer (HTTP 429/404...) stays in attempts and access_failures,
      has no token counter and costs 0, its HTTP status is the proof;
    - a model with no dated paid route of the exact same model has no price: N/A, never 0;
    - coverage = costed_attempts / known_usage_attempts; if one answered call cannot be costed,
      the total is N/A and the known subtotal is given;
    - API equivalent and real spend are two separate columns, never added;
    - per question = total / 20 (questions asked, not answers returned);
    - outcome of a model on a question = its LAST attempt: right if the value equals our
      reference, wrong if it is another value, no answer if it returned no value.
"""
import csv
import importlib.util
import json
import sys
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent            # td3/
REPO = HERE.parent
KIT = REPO / "kit"
TRACES_TD1 = REPO / "td1" / "traces-td1.csv"
TRACES_DAY = HERE / "traces-day-model.csv"
REFERENCE = REPO / "td1" / "reference-td1.csv"
PRICES = HERE / "day-prices.csv"
QUESTIONS = KIT / "questions-td1.json"
OUT_TABLE = HERE / "configuration-table-td3.csv"
OUT_CALLS = HERE / "cost-per-call-td3.csv"

N_QUESTIONS = 20
MILLION = Decimal(1_000_000)

M120 = ("groq", "openai/gpt-oss-120b")
M20 = ("groq", "openai/gpt-oss-20b")
NORTH = ("openrouter", "cohere/north-mini-code:free")
QWEN = ("groq", "qwen/qwen3.8-27b")
DOTS = ("openrouter", "dots-studio/dots-3-note-preview:free")
DAY = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")

SHORT = {M120: "gpt-oss-120b", M20: "gpt-oss-20b", NORTH: "north-mini-code:free",
         QWEN: "qwen3.8-27b", DOTS: "dots-3-note-preview:free", DAY: "ling-3.0-flash-sante:free (day model)"}

# Real spend: proof per model (the raw cost_native field is kept as it is in the traces).
SPEND_EVIDENCE = {
    M120: "Groq Free plan: 'Free Tier Active' read in the Groq console after the batch of 21/10/2026 "
          "(td1/notes/run-notes-td1.md, table 'Counters after the batch', row A); cost_native empty in the trace",
    M20: "Groq Free plan: 'Free Tier Active' read in the Groq console after the batch of 21/10/2026 "
         "(td1/notes/run-notes-td1.md, table 'Counters after the batch', row B); cost_native empty in the trace",
    QWEN: "Groq Free plan, no payment method, 21/10/2026 (td1/five-model-summary-en.csv, row qwen/qwen3.8-27b, "
          "column access_used); cost_native empty in the trace",
    NORTH: "cost_native = 0 on the 20 calls (td1/traces-td1.csv); OpenRouter free tier, $0 spent on 21/10/2026 "
           "(td1/notes/run-notes-td1.md, row C)",
    DOTS: "cost_native = 0 on the 20 calls (td1/traces-td1.csv); OpenRouter Activity $0.00 spent "
          "(td1/notes/openrouter-activity-E-2026-10-21.csv)",
    DAY: "cost_native = 0 on the 20 replayed lines (td3/traces-day-model.csv, run of 2026-09-25); "
         "replay: no call made by the sub-group, not a consumption of the day",
}


def load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, KIT / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


SKELETON = load_module("student_skeleton", "skeleton-multi-llm-en.py")
ROUTING = load_module("atelier_routage", "atelier-routage.py")

# question type (kit/questions-td1.json) -> family code of kit/atelier-routage.py
FAMILY = {
    "period": "period",
    "product list": "product",
    "period + product list": "period+product",
    "age on a reference date": "age_ref",
    "age at the time of the order": "age_order",
    "period + age on a reference date": "period+age_ref",
    "age on a reference date + product list": "age_ref+product",
    "period + age on a reference date + product list": "period+age_ref+product",
    "period + age at the time of the order": "period+age_order",
}
# resource id of kit/atelier-routage.py -> model of the traces
RESOURCE_MODEL = {
    "groq-gpt-oss-20b-free": M20, "groq-gpt-oss-20b-ondemand": M20,
    "groq-gpt-oss-120b-free": M120, "groq-gpt-oss-120b-ondemand": M120,
    "openrouter-north-mini-free": NORTH, "openrouter-dots-free": DOTS, "groq-qwen-free": QWEN,
}


# ------------------------------------------------------------------ inputs
def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_calls():
    """Every call, in file order, with its file and line number (header = line 1)."""
    calls = []
    for path in (TRACES_TD1, TRACES_DAY):
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            end = 1                                     # header = line 1
            for row in reader:
                start, end = end + 1, reader.line_num   # a row spans several lines (multi-line SQL)
                row["_file"] = path.relative_to(REPO).as_posix()
                row["_line"] = f"{start}-{end}" if end > start else str(start)
                row["_member"] = (row["provider"], row["model_requested"])
                calls.append(row)
    return calls


def load_prices():
    prices = {}
    for row in read_csv(PRICES):
        try:
            prices[row["model_id"]] = {"in": Decimal(row["input_usd_per_million"]),
                                       "out": Decimal(row["output_usd_per_million"]),
                                       "date": row["price_date"], "source": row["price_source"],
                                       "route": f'{row["provider"]} {row["paid_route"]}'}
        except Exception:                               # N/A: no paid route of the exact same model
            prices[row["model_id"]] = None
    return prices


# ------------------------------------------------------------------ one call
def answered(call):
    """A call that returned an answer with its token counters (known usage)."""
    return call["http_status"] == "200" and call["tokens_prompt"] != "" and call["tokens_completion"] != ""


def call_cost(call, prices):
    """API-equivalent cost of one call: Decimal, Decimal(0) for a refused call, None for N/A."""
    if not answered(call):
        return Decimal(0) if call["http_status"] not in ("", "200") else None
    price = prices.get(call["model_requested"])
    if price is None:
        return None
    return (int(call["tokens_prompt"]) * price["in"] + int(call["tokens_completion"]) * price["out"]) / MILLION


# ------------------------------------------------------------------ outcomes
def last_attempts(calls):
    last = {}
    for call in calls:
        last[(call["case_id"], call["_member"])] = call
    return last


def value_of(call):
    ok = call is not None and call["verdict"] in {"correct", "incorrect"} and call["value"] != ""
    return int(call["value"]) if ok else None


def outcome(value, reference):
    if value is None:
        return "no answer"
    return "right" if value == reference else "wrong"


def single(member, cases, last, reference):
    plan = {}
    for case in cases:
        plan[case] = {"members": [member], "result": outcome(value_of(last.get((case, member))), reference[case])}
    return plan


def quorum(members, k, cases, last, reference):
    plan = {}
    for case in cases:
        proposals = []
        for provider, model in members:
            v = value_of(last.get((case, (provider, model))))
            proposals.append(SimpleNamespace(provider=provider, model_requested=model, value=v,
                                             verdict="executed" if v is not None else "error"))
        result = SKELETON.Orchestrateur.vote_k_sur_n(None, proposals, k)   # the vote decides first
        plan[case] = {"members": list(members),
                      "result": outcome(result["value"], reference[case]) if result["consensus"] else "no answer"}
    return plan


def routing(cases, last, reference, types):
    """Our TD 2 rule as code: choose() of kit/atelier-routage.py, base request of its scenarios."""
    base = {"high_impact": False, "customer_facing": False, "can_wait": True,
            "deadline_minutes": 120, "budget": 0.01}
    plan = {}
    for case in cases:
        decision = ROUTING.choose({**base, "family": FAMILY[types[case]]}, ROUTING.RESOURCES)
        if decision["action"] != "run":
            plan[case] = {"members": [], "result": "no answer", "route": decision["action"]}
            continue
        member = RESOURCE_MODEL[decision["resource"]]
        plan[case] = {"members": [member], "route": decision["resource"],
                      "result": outcome(value_of(last.get((case, member))), reference[case])}
    return plan


# ------------------------------------------------------------------ one configuration
def fmt(d):
    if d is None:
        return "N/A"
    text = format(d.normalize(), "f")
    return "0" if text in ("0", "-0") else text


def build_line(name, panel, threshold, plan, calls, prices, extra_limits):
    rows_calls = [c for c in calls if c["case_id"] in plan and c["_member"] in plan[c["case_id"]]["members"]]
    members = sorted({c["_member"] for c in rows_calls}, key=lambda m: list(SHORT).index(m))
    attempts = len(rows_calls)
    known = [c for c in rows_calls if answered(c)]
    failures = [c for c in rows_calls if not answered(c)]
    costs = [call_cost(c, prices) for c in known]
    costed = [x for x in costs if x is not None]
    subtotal = sum(costed, Decimal(0))
    complete = len(costed) == len(known)
    total = subtotal if complete else None
    counts = {k: sum(p["result"] == k for p in plan.values()) for k in ("right", "wrong", "no answer")}
    assert sum(counts.values()) == N_QUESTIONS, name
    natures = sorted({c["nature"] for c in rows_calls})
    priced = [m for m in members if prices.get(m[1])]
    unpriced = [m for m in members if not prices.get(m[1])]
    price_date = "; ".join(f"{SHORT[m]} {prices[m[1]]['date']}" for m in priced) or "N/A"
    price_source = "; ".join(f"{SHORT[m]}: td3/day-prices.csv ({prices[m[1]]['route']}, {prices[m[1]]['source']})"
                             for m in priced)
    if unpriced:
        price_source = "; ".join(filter(None, [price_source,
                                               ", ".join(SHORT[m] for m in unpriced)
                                               + ": no paid route of the exact same model (td3/day-prices.csv, N/A)"]))
    limits = list(extra_limits)
    if not complete:
        limits.append(f"API equivalent N/A: {len(known) - len(costed)} answered call(s) of "
                      + ", ".join(SHORT[m] for m in unpriced) + " have no dated price; known subtotal covers "
                      f"{len(costed)} of {len(known)} answered calls and is not the cost of the configuration")
    if failures:
        limits.append(f"{len(failures)} call(s) refused before any answer (HTTP "
                      + ", ".join(sorted({c['http_status'] for c in failures})) + "), counted in attempts, cost 0")
    if "replay" in natures:
        limits.append("day-model lines are replayed (run of 2026-09-25): counters of that run, not a consumption of the day")
    limits.append("one batch of 20 questions, one run per cell: no general error rate")
    line = {
        "configuration": name, "panel": panel, "threshold": threshold, "case_ids": "C01-C20",
        "nature": " + ".join(n for n in ("real", "replay") if n in natures),
        "questions_submitted": N_QUESTIONS,
        "correct": counts["right"], "incorrect": counts["wrong"], "abstentions": counts["no answer"],
        "access_failures": len(failures), "attempts": attempts,
        "known_usage_attempts": len(known), "costed_attempts": len(costed),
        "coverage": f"{len(costed)}/{len(known)}",
        "input_tokens": sum(int(c["tokens_prompt"]) for c in known),
        "output_tokens": sum(int(c["tokens_completion"]) for c in known),
        "elapsed_seconds": fmt(sum((Decimal(c["latency_ms"]) for c in rows_calls), Decimal(0)) / 1000),
        "actual_spend_usd_ex_tax": "0",
        "actual_spend_evidence": " | ".join(f"{SHORT[m]}: {SPEND_EVIDENCE[m]}" for m in members),
        "api_equivalent_usd_ex_tax": fmt(total),
        "known_subtotal_usd_ex_tax": fmt(subtotal) if costed else "N/A",
        "api_equivalent_per_question_usd_ex_tax": fmt(total / N_QUESTIONS) if total is not None else "N/A",
        "price_date": price_date, "price_source": price_source or "N/A",
        "trace_file": "; ".join(sorted({c["_file"] for c in rows_calls})),
        "limitations": "; ".join(limits),
    }
    call_rows = []
    for c in rows_calls:
        cost = call_cost(c, prices) if answered(c) else Decimal(0)
        price = prices.get(c["model_requested"])
        missing = []
        if not answered(c):
            missing.append(f"no token counter: refused before any answer (HTTP {c['http_status']}), cost 0")
        elif price is None:
            missing.append("no dated paid price of the exact same model: N/A")
        call_rows.append({
            "configuration": name, "case_id": c["case_id"], "attempt_id": f'{c["cell_id"]}#{c["attempts"]}',
            "model_id": c["model_requested"], "provider": c["provider"], "nature": c["nature"],
            "input_tokens": c["tokens_prompt"] if answered(c) else "N/A",
            "output_tokens": c["tokens_completion"] if answered(c) else "N/A",
            "native_cost_usd_ex_tax": c["cost_native"] if c["cost_native"] != "" else "N/A",
            "paid_comparator": price["route"] if price else "N/A",
            "input_usd_ex_tax_per_million": fmt(price["in"]) if price else "N/A",
            "output_usd_ex_tax_per_million": fmt(price["out"]) if price else "N/A",
            "price_date": price["date"] if price else "N/A",
            "price_source_url": price["source"] if price else "N/A",
            "calculated_api_equivalent_usd_ex_tax": fmt(cost),
            "evidence": f'{c["_file"]} lines {c["_line"]}, cell_id {c["cell_id"]} attempt {c["attempts"]} '
                        f'(HTTP {c["http_status"]}, verdict {c["verdict"]})',
            "missing_fields": "; ".join(missing),
        })
    return line, call_rows


def configurations(calls, reference, types):
    cases = sorted(reference)
    last = last_attempts(calls)
    p_td2 = [M120, NORTH, QWEN]
    p_day = [M120, M20, DAY]
    p_five = [M120, M20, NORTH, QWEN, DOTS]
    route_plan = routing(cases, last, reference, types)
    no_age = [c for c in cases if route_plan[c]["members"] == [M20]]
    age = [c for c in cases if route_plan[c]["members"] == [M120]]
    return [
        ("L1 openai/gpt-oss-20b alone", "openai/gpt-oss-20b", "single model",
         single(M20, cases, last, reference), []),
        ("L2 openai/gpt-oss-120b alone", "openai/gpt-oss-120b", "single model",
         single(M120, cases, last, reference), []),
        ("L3 day model alone (inclusionai/ling-3.0-flash-sante:free)", "inclusionai/ling-3.0-flash-sante:free",
         "single model", single(DAY, cases, last, reference), []),
        ("L4 2-of-3 quorum of TD 2", "openai/gpt-oss-120b; cohere/north-mini-code:free; qwen/qwen3.8-27b",
         "k=2 of n=3", quorum(p_td2, 2, cases, last, reference),
         ["each member called on every question, last attempt votes (as in td2/A-quorum/vote_td2.py)"]),
        ("L5 2-of-3 quorum of the day", "openai/gpt-oss-120b; openai/gpt-oss-20b; inclusionai/ling-3.0-flash-sante:free",
         "k=2 of n=3", quorum(p_day, 2, cases, last, reference),
         ["each member called on every question, last attempt votes; day model replayed"]),
        ("L6 routing rule of TD 2", "no age -> openai/gpt-oss-20b; age -> openai/gpt-oss-120b",
         "none (one model per question)", route_plan,
         ["rule td2/C-routing/routing-rule-td2.md applied by choose() of kit/atelier-routage.py, all routes available, "
          "internal-dashboard checks; no age (" + ", ".join(no_age) + ") -> gpt-oss-20b; age ("
          + ", ".join(age) + ") -> gpt-oss-120b"]),
        ("L7 3-of-5 quorum of TD 2 (optional)", "; ".join(m[1] for m in p_five), "k=3 of n=5",
         quorum(p_five, 3, cases, last, reference),
         ["each member called on every question, last attempt votes"]),
    ]


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    calls = load_calls()
    prices = load_prices()
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(REFERENCE)}
    types = {q["id"]: q["type"] for q in json.loads(QUESTIONS.read_text(encoding="utf-8"))["questions"]}
    table, call_rows = [], []
    for name, panel, threshold, plan, limits in configurations(calls, reference, types):
        line, rows = build_line(name, panel, threshold, plan, calls, prices, limits)
        table.append(line)
        call_rows.extend(rows)
    write_csv(OUT_TABLE, table)
    write_csv(OUT_CALLS, call_rows)

    head = f"{'configuration':62} {'att':>4} {'fail':>4} {'known':>5} {'cov':>6} {'in':>6} {'out':>6} " \
           f"{'api_eq_usd':>12} {'subtotal':>12} {'per_q':>13} {'R':>3} {'W':>3} {'NA':>3}"
    print(head)
    for t in table:
        print(f"{t['configuration']:62} {t['attempts']:>4} {t['access_failures']:>4} {t['known_usage_attempts']:>5} "
              f"{t['coverage']:>6} {t['input_tokens']:>6} {t['output_tokens']:>6} {t['api_equivalent_usd_ex_tax']:>12} "
              f"{t['known_subtotal_usd_ex_tax']:>12} {t['api_equivalent_per_question_usd_ex_tax']:>13} "
              f"{t['correct']:>3} {t['incorrect']:>3} {t['abstentions']:>3}")
    # check: each line total = sum of its call lines
    for t in table:
        s = sum((Decimal(r["calculated_api_equivalent_usd_ex_tax"]) for r in call_rows
                 if r["configuration"] == t["configuration"] and r["calculated_api_equivalent_usd_ex_tax"] != "N/A"),
                Decimal(0))
        assert fmt(s) == t["known_subtotal_usd_ex_tax"] or (t["known_subtotal_usd_ex_tax"] == "N/A" and s == 0)
    print(f"\nwritten: {OUT_TABLE.relative_to(REPO).as_posix()} ({len(table)} lines), "
          f"{OUT_CALLS.relative_to(REPO).as_posix()} ({len(call_rows)} call lines)")


if __name__ == "__main__":
    main()
