#!/usr/bin/env python3
"""TD 3, Steps 2 and 5 (pair B: Jean-Walter, Noé). No network, no key.

    python td3/decision_b.py            # from the repository root (works from any folder)

Step 2 - check pair A's outcomes, not recompute them blind:
    - reads td1/traces-td1.csv and td3/traces-day-model.csv on its own (last attempt per cell),
      compares each value with td1/reference-td1.csv, and rebuilds the per-question matrix
      (5 TD 1 models + day model);
    - recomputes correct / incorrect / abstentions of each line of
      td3/configuration-table-td3.csv: single model = value vs reference; quorum = our
      vote_k_sur_n (kit/skeleton-multi-llm-en.py) on the members' last attempts, a member
      with no value stays in n and does not vote; routing = choose() of kit/atelier-routage.py;
    - asserts that every count equals pair A's table, and prints the vote decisions of the two
      2-of-3 panels question by question (with and without the day model);
    - computes the total cost per question for our use case (td3/decision.md).

Step 5 - modified case (td3/modified-case-en.md: openai/gpt-oss-120b withdrawn, HTTP 404):
    - replaces every call of gpt-oss-120b by ONE refused call per question (HTTP 404, no value,
      no token, cost 0), keeps every other trace line as it is;
    - routing: our rule keeps its text; a question routed to gpt-oss-120b gets the refused call,
      then choose() is asked again with both gpt-oss-120b routes unavailable (no reset known):
      the age family has no other validated route, so the rule abstains (no answer);
    - rebuilds the 7 lines with pair A's own build_line(), and writes td3/modified-case-table.csv
      (same columns as td3/configuration-table-td3.csv, which is not touched).
"""
import csv
import importlib.util
import sys
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

spec = importlib.util.spec_from_file_location("build_table_td3", HERE / "build_table_td3.py")
A = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = A
spec.loader.exec_module(A)          # pair A's module: same readers, same vote, same routing code

TABLE_A = HERE / "configuration-table-td3.csv"
OUT_MODIFIED = HERE / "modified-case-table.csv"

# ------------------------------------------------------------------ use case (td3/decision.md, section 2)
# Internal dashboard of the sales team. Assumptions of the sub-group, not measured (see decision.md):
#   one analyst hour = 50 USD (loaded cost, round assumption);
#   error      = wrong figure noticed later: 2 h to trace, correct and re-send the weekly report = 100 USD;
#   abstention = the analyst writes and checks the SQL by hand: 15 min = 12.50 USD.
COST_ERROR = Decimal("100")
COST_ABSTENTION = Decimal("12.50")

ORDER = [A.M120, A.M20, A.QWEN, A.NORTH, A.DOTS, A.DAY]
NAMES = {A.M120: "120b", A.M20: "20b", A.QWEN: "qwen", A.NORTH: "north", A.DOTS: "dots", A.DAY: "day"}


def independent_matrix(calls, reference):
    """Last attempt of each (question, model), read without pair A's helpers."""
    last = {}
    for c in calls:
        last[(c["case_id"], (c["provider"], c["model_requested"]))] = c
    matrix = {}
    for case in sorted(reference):
        for m in ORDER:
            c = last.get((case, m))
            if c is None or c["value"] == "" or c["verdict"] not in ("correct", "incorrect"):
                matrix[case, m] = ("-", None)
            else:
                v = int(c["value"])
                matrix[case, m] = ("R" if v == reference[case] else "W", v)
    return matrix


def my_vote(values, k):
    """Plain re-implementation of the contract, used only to cross-check vote_k_sur_n."""
    counts = {}
    for v in values:
        if v is not None:
            counts[v] = counts.get(v, 0) + 1
    best = max(counts.items(), key=lambda kv: kv[1], default=(None, 0))
    return best[0] if best[1] >= k else None


def check_vote(members, k, case, matrix):
    proposals = [SimpleNamespace(provider=p, model_requested=m, value=matrix[case, (p, m)][1],
                                 verdict="executed" if matrix[case, (p, m)][1] is not None else "error")
                 for p, m in members]
    res = A.SKELETON.Orchestrateur.vote_k_sur_n(None, proposals, k)
    mine = my_vote([pr.value for pr in proposals], k)
    assert (res["value"] if res["consensus"] else None) == mine, (case, members)
    return res


def total_cost(per_q_calls, wrong, no_answer):
    risk = Decimal(wrong) / 20 * COST_ERROR + Decimal(no_answer) / 20 * COST_ABSTENTION
    if per_q_calls == "N/A":
        return "N/A", risk
    return Decimal(per_q_calls) + risk, risk


def print_costs(table, title):
    print(f"\n{title}  (E = {COST_ERROR} USD, A = {COST_ABSTENTION} USD)")
    print(f"{'configuration':62} {'calls/q':>12} {'wrong':>9} {'no ans':>9} {'risk part':>10} {'total/q':>14} {'known sub/q':>12}")
    for t in table:
        calls = t["api_equivalent_per_question_usd_ex_tax"]
        tot, risk = total_cost(calls, int(t["incorrect"]), int(t["abstentions"]))
        sub = t["known_subtotal_usd_ex_tax"]
        sub_q = A.fmt(Decimal(sub) / 20) if sub not in ("N/A", "") else "N/A"
        print(f"{t['configuration']:62} {calls:>12} {t['incorrect'] + ' of 20':>9} {t['abstentions'] + ' of 20':>9} "
              f"{A.fmt(risk):>10} {A.fmt(tot) if tot != 'N/A' else 'N/A':>14} {sub_q:>12}")


# ------------------------------------------------------------------ step 5: modified case
def withdraw_120b(calls):
    """Every gpt-oss-120b call -> one refused call per question (HTTP 404, no value, no token)."""
    out, done = [], set()
    for c in calls:
        if c["_member"] != A.M120:
            out.append(c)
            continue
        if c["case_id"] in done:
            continue
        done.add(c["case_id"])
        out.append(dict(c, value="", verdict="error", verdict_detail="model withdrawn by the provider",
                        http_status="404", error="HTTP 404: model withdrawn (td3/modified-case-en.md)",
                        latency_ms="0", tokens_prompt="", tokens_completion="", tokens_reasoning="",
                        cost_native="", attempts="1", nature="modified case (derived from TD 1 trace)",
                        _line=c["_line"] + " (replaced: modified case)"))
    return out


def routing_withdrawn(cases, last, reference, types):
    base = {"high_impact": False, "customer_facing": False, "can_wait": True,
            "deadline_minutes": 120, "budget": 0.01}
    gone = [dict(r, available=False, reset_minutes=None) if r["id"].startswith("groq-gpt-oss-120b") else dict(r)
            for r in A.ROUTING.RESOURCES]
    plan = {}
    for case in cases:
        req = {**base, "family": A.FAMILY[types[case]]}
        first = A.ROUTING.choose(req, A.ROUTING.RESOURCES)
        member = A.RESOURCE_MODEL[first["resource"]]
        if member != A.M120:                                    # rule never touches the withdrawn model
            plan[case] = {"members": [member], "route": first["resource"],
                          "result": A.outcome(A.value_of(last.get((case, member))), reference[case])}
            continue
        second = A.ROUTING.choose(req, gone)                    # 404 -> what the rule says next
        if second["action"] != "run":
            plan[case] = {"members": [M120], "route": f"404 then {second['action']}", "result": "no answer"}
        else:
            nxt = A.RESOURCE_MODEL[second["resource"]]
            plan[case] = {"members": [M120, nxt], "route": f"404 then {second['resource']}",
                          "result": A.outcome(A.value_of(last.get((case, nxt))), reference[case])}
    return plan


M120 = A.M120


def main():
    calls = A.load_calls()
    prices = A.load_prices()
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in A.read_csv(A.REFERENCE)}
    types = {q["id"]: q["type"] for q in __import__("json").loads(A.QUESTIONS.read_text(encoding="utf-8"))["questions"]}
    cases = sorted(reference)

    # ---- 1. matrix models x questions
    mx = independent_matrix(calls, reference)
    print("1. Matrix models x questions (last attempt; R right, W wrong, - no value)")
    print("case " + " ".join(f"{NAMES[m]:>6}" for m in ORDER) + "  type")
    for case in cases:
        print(f"{case}  " + " ".join(f"{mx[case, m][0]:>6}" for m in ORDER) + f"  {types[case]}")
    for m in ORDER:
        r = sum(mx[c, m][0] == "R" for c in cases)
        w = [c for c in cases if mx[c, m][0] == "W"]
        n = [c for c in cases if mx[c, m][0] == "-"]
        age_fail = all("age" in types[c] for c in w + n)
        print(f"  {NAMES[m]:>6}: {r} right, {len(w)} wrong {w}, {len(n)} no value {n}; all failures on age: {age_fail}")

    # ---- 2. votes, with and without the day model
    p_td2 = [A.M120, A.NORTH, A.QWEN]
    p_day = [A.M120, A.M20, A.DAY]
    p_five = [A.M120, A.M20, A.NORTH, A.QWEN, A.DOTS]
    print("\n2. Vote decisions (vote_k_sur_n, cross-checked against a plain re-implementation)")
    print(f"{'case':5} {'L4 2-of-3 TD2 (120b,north,qwen)':34} {'L5 2-of-3 day (120b,20b,day)':34} {'L7 3-of-5':20}")
    for case in cases:
        cols = []
        for members, k in ((p_td2, 2), (p_day, 2), (p_five, 3)):
            res = check_vote(members, k, case, mx)
            if res["consensus"]:
                ok = "right" if res["value"] == reference[case] else "WRONG"
                cols.append(f"{res['value']} ({res['votes']} votes) {ok}")
            else:
                cols.append(f"abstain (max {res['votes']})")
        print(f"{case:5} {cols[0]:34} {cols[1]:34} {cols[2]:20}")

    # ---- 3. pair A's counts, checked
    table_a = A.read_csv(TABLE_A)
    last = A.last_attempts(calls)
    print("\n3. Pair A's table checked (correct / incorrect / abstentions)")
    for (name, _, _, plan, _), t in zip(A.configurations(calls, reference, types), table_a):
        mine = [sum(p["result"] == k for p in plan.values()) for k in ("right", "wrong", "no answer")]
        theirs = [int(t["correct"]), int(t["incorrect"]), int(t["abstentions"])]
        assert name == t["configuration"] and mine == theirs and sum(mine) == 20, (name, mine, theirs)
        print(f"  {name:62} {mine[0]:>2} / {mine[1]:>2} / {mine[2]:>2}  = A: OK")
    # single models: also from the independent matrix
    for name, m in (("L1", A.M20), ("L2", A.M120), ("L3", A.DAY)):
        t = next(x for x in table_a if x["configuration"].startswith(name))
        assert sum(mx[c, m][0] == "R" for c in cases) == int(t["correct"])
        assert sum(mx[c, m][0] == "W" for c in cases) == int(t["incorrect"])

    print_costs(table_a, "4. Total cost per question, first table")

    # ---- 5. modified case
    calls_mod = withdraw_120b(calls)
    last_mod = A.last_attempts(calls_mod)
    route_mod = routing_withdrawn(cases, last_mod, reference, types)
    configs = A.configurations(calls_mod, reference, types)
    rows = []
    for name, panel, threshold, plan, limits in configs:
        if name.startswith("L6"):
            plan = route_mod
            age = [c for c in cases if route_mod[c]["members"][0] == M120]
            limits = [l for l in limits if not l.startswith("rule ")] + [
                "rule td2/C-routing/routing-rule-td2.md unchanged; no age (" +
                ", ".join(c for c in cases if c not in age) + ") -> gpt-oss-20b; age (" + ", ".join(age) +
                ") -> gpt-oss-120b refused (HTTP 404), then choose() with both gpt-oss-120b routes unavailable: "
                "no other route validated for age -> abstain (no answer)"]
        if A.M120 in [m for p in plan.values() for m in p["members"]]:
            limits = ["modified case: openai/gpt-oss-120b withdrawn, one refused call (HTTP 404) per question "
                      "sent to it, no value, no token, cost 0"] + list(limits)
        line, _ = A.build_line(name, panel, threshold, plan, calls_mod, prices, limits)
        if line["limitations"].startswith("modified case"):     # real/replay lines + derived refused calls
            line["nature"] = " + ".join(filter(None, [line["nature"], "modified case"]))
        if line["known_usage_attempts"] == 0:                     # only refused calls: known, cost 0
            line["known_subtotal_usd_ex_tax"] = "0"
        rows.append(line)
    A.write_csv(OUT_MODIFIED, rows)

    print("\n5. Modified case: line by line (first table -> modified table)")
    keys = ["attempts", "access_failures", "known_usage_attempts", "coverage", "correct", "incorrect", "abstentions",
            "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax", "api_equivalent_per_question_usd_ex_tax"]
    for old, new in zip(table_a, rows):
        assert int(new["correct"]) + int(new["incorrect"]) + int(new["abstentions"]) == 20
        diff = {k: (old[k], new[k]) for k in keys if str(old[k]) != str(new[k])}
        print(f"  {old['configuration']}: " + ("unchanged" if not diff else
              "; ".join(f"{k} {a} -> {b}" for k, (a, b) in diff.items())))
    print("\n  L6 routes:", {c: route_mod[c]["route"] for c in cases})
    print("\n  Votes after the withdrawal:")
    for case in cases:
        mxm = dict(mx)
        mxm[case, A.M120] = ("-", None)
        cols = []
        for members, k in ((p_td2, 2), (p_day, 2), (p_five, 3)):
            res = check_vote(members, k, case, mxm)
            cols.append((f"{res['value']} " + ("right" if res["value"] == reference[case] else "WRONG"))
                        if res["consensus"] else f"abstain (max {res['votes']})")
        print(f"  {case:5} {cols[0]:30} {cols[1]:30} {cols[2]:30}")

    print_costs([{k: str(v) for k, v in r.items()} for r in rows], "6. Total cost per question, modified table")
    print(f"\nwritten: {OUT_MODIFIED.relative_to(REPO).as_posix()} ({len(rows)} lines)")


if __name__ == "__main__":
    main()
