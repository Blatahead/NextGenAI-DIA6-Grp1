#!/usr/bin/env python3
"""TD 3: the three slides (French version), generated from the files of the repository. No network.

    python td3/build_slides_td3.py      # from the repository root: writes td3/slides-td3-fr.html

Then print it to PDF (16:9, one slide per page), for example with Chrome:
    chrome --headless --no-pdf-header-footer --print-to-pdf=td3/slides-td3-fr.pdf td3/slides-td3-fr.html

Every figure is read or computed here, not typed:
    grid of slide 1      last attempt of each model in td1/traces-td1.csv and td3/traces-day-model.csv,
                         compared with td1/reference-td1.csv
    prices               td3/day-prices.csv
    votes of slide 2     our vote_k_sur_n through td3/build_table_td3.py (same plans as the table)
    costs of slide 3     td3/configuration-table-td3.csv and td3/modified-case-table.csv
    tipping points       computed from those tables (same formulas as td3/analysis.md)
    Wilson interval      n = 20, z = 1.96
Typed, with their source: E = 100 USD and A = 12.50 USD (td3/decision.md section 2) and the C10 checks
(td2/B-consensus/td2-wrong-consensus-run.txt, sections 4a and 4b).
The figures of slide 3 are those of td3/slide3-sources.md.
"""
import csv
import html
import importlib.util
import json
import math
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = HERE / "slides-td3-fr.html"

spec = importlib.util.spec_from_file_location("build_table_td3", HERE / "build_table_td3.py")
bt = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = bt
spec.loader.exec_module(bt)

E = Decimal(100)        # td3/decision.md section 2 (assumption of the sub-group)
A = Decimal("12.5")     # td3/decision.md section 2 (assumption of the sub-group)

# C10, read in td2/B-consensus/td2-wrong-consensus-run.txt (sections 2-4)
C10 = {"lines_ref": 73, "lines_missed": 59, "fixture_expected": 110, "fixture_shared": 10,
       "invariant_all": 2826250, "invariant_shared": 907310}


def read(path):
    with path.open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def d(x):
    return Decimal(x)


def wilson(k, n=20, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), centre + half


def pct(x):
    return "0 %" if x < 0.0005 else f"{x * 100:.1f} %"


def esc(t):
    return html.escape(str(t), quote=False)


def cents(v):
    return f"{int(v):,}".replace(",", " ")


# ------------------------------------------------------------------ data
calls = bt.load_calls()
prices_rows = read(bt.PRICES)
reference = {r["case_id"]: int(r["revenue_cents"]) for r in read(bt.REFERENCE)}
types = {q["id"]: q["type"] for q in json.loads(bt.QUESTIONS.read_text(encoding="utf-8"))["questions"]}
cases = sorted(reference)
AGE = [c for c in cases if "age" in types[c]]
last = bt.last_attempts(calls)
table = {r["configuration"].split()[0]: r for r in read(HERE / "configuration-table-td3.csv")}
modified = {r["configuration"].split()[0]: r for r in read(HERE / "modified-case-table.csv")}
plans = {name.split()[0]: plan for name, _, _, plan, _ in bt.configurations(calls, reference, types)}

MODELS = [(bt.M120, "gpt-oss-120b", "Groq"), (bt.M20, "gpt-oss-20b", "Groq"), (bt.QWEN, "qwen3.8-27b", "Groq"),
          (bt.NORTH, "north-mini-code:free", "OpenRouter"), (bt.DOTS, "dots-3-note-preview:free", "OpenRouter"),
          (bt.DAY, "ling-3.0-flash-sante:free", "modèle du jour, rejoué")]


def cell(member, case):
    row = last.get((case, member))
    v = bt.value_of(row)
    if v is None:
        return "na"
    return "ok" if v == reference[case] else "ko"


grid = {m: {c: cell(m, c) for c in cases} for m, _, _ in MODELS}
fails = {m: sum(s != "ok" for s in grid[m].values()) for m, _, _ in MODELS}
total_fails = sum(fails.values())
fails_on_age = sum(1 for m, _, _ in MODELS for c in AGE if grid[m][c] != "ok")
no_age_cases = [c for c in cases if c not in AGE]
no_age_right = sum(grid[m][c] == "ok" for m, _, _ in MODELS for c in no_age_cases)
age_right = sum(grid[m][c] == "ok" for m, _, _ in MODELS for c in AGE)
no_age_all_right = all(grid[m][c] == "ok" for m, _, _ in MODELS for c in cases if c not in AGE)

c10_values = {short: bt.value_of(last.get(("C10", m))) for m, short, _ in MODELS}

pq = {k: table[k]["api_equivalent_per_question_usd_ex_tax"] for k in table}
wrong = {k: int(table[k]["incorrect"]) for k in table}
noans = {k: int(table[k]["abstentions"]) for k in table}


def total(k, src=table):
    part = Decimal(src[k]["incorrect"]) / 20 * E + Decimal(src[k]["abstentions"]) / 20 * A
    p = src[k]["api_equivalent_per_question_usd_ex_tax"]
    return part, (None if p == "N/A" else d(p) + part)


e_star = (d(pq["L6"]) - d(pq["L1"])) / (Decimal(wrong["L1"] - wrong["L6"]) / 20)
no_age = [c for c in cases if c not in AGE]


def cost_of(model, subset):
    return sum((bt.call_cost(c, bt.load_prices()) for c in calls
                if c["model_requested"] == model and c["case_id"] in subset and bt.answered(c)), Decimal(0))


factor = cost_of("openai/gpt-oss-120b", no_age) / cost_of("openai/gpt-oss-20b", no_age)
lo0, hi0 = wilson(0)
lo2, hi2 = wilson(2)
l6_mod_total = total("L6", modified)[1]
withdrawal = l6_mod_total - total("L6")[1]
l5_known_pq = d(table["L5"]["known_subtotal_usd_ex_tax"]) / 20

# ------------------------------------------------------------------ slide 1
age_set = set(AGE)
head = "".join(f'<th class="{"age" if c in age_set else ""}">{c[1:]}</th>' for c in cases)
glyph = {"ok": "✓", "ko": "✗", "na": "–"}
rows = ""
for m, short, route in MODELS:
    tds = "".join(f'<td class="c {grid[m][c]}{" agecol" if c in age_set else ""}">{glyph[grid[m][c]]}</td>' for c in cases)
    right = 20 - fails[m]
    rows += (f'<tr><th class="model"><span class="mname">{esc(short)}</span><span class="route">{esc(route)}</span></th>'
             f'{tds}<td class="score"><b>{right}</b>/20</td></tr>')

price_rows = ""
for r in prices_rows:
    name = r["model_id"].split("/")[1]
    if r["input_usd_per_million"] == "N/A":
        why = "aucun point d'accès" if "no endpoint" in r["paid_route"] else "pas de route payante du même modèle"
        price_rows += f'<tr><td>{esc(name)}</td><td colspan="2" class="na-txt">N/A : {why}</td></tr>'
    else:
        upd = r["status"] == "updated"
        old = f'{r["kit_input_usd_per_million"]} / {r["kit_output_usd_per_million"]}'
        price_rows += (f'<tr><td>{esc(name)}</td><td class="num{" upd" if upd else ""}">{r["input_usd_per_million"]} / '
                       f'{r["output_usd_per_million"]}</td><td class="num old">{old if upd else "inchangé"}</td></tr>')

slide1 = f"""
<section class="slide">
  <header><span class="num">1 / 3</span><h1>Les modèles comparés : 6 modèles × 20 questions</h1>
  <p class="lead">Tous les échecs sont sur l'âge : <b>{fails_on_age} échecs sur {total_fails}</b> tombent sur les 10 questions avec un filtre d'âge ; sur les 10 autres, les 6 modèles ont juste.</p></header>
  <div class="cols">
    <div class="left">
      <table class="grid">
        <thead><tr><th class="model corner">Question C…</th>{head}<th class="score">Justes</th></tr>
        <tr class="band"><th></th>{"".join(f'<th class="{"age" if c in age_set else ""}">{"âge" if c in age_set else ""}</th>' for c in cases)}<th></th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
      <div class="contrast"><div><span class="big">{no_age_right} / {6 * len(no_age_cases)}</span> cellules justes sur les questions <b>sans âge</b></div><div><span class="big bad">{age_right} / {6 * len(AGE)}</span> cellules justes sur les questions <b>avec âge</b></div></div>
      <p class="legend"><span class="sw ok">✓</span> juste <span class="sw ko">✗</span> valeur fausse <span class="sw na">–</span> pas de valeur (SQL invalide ou refusé, appel non abouti) · <span class="agekey"></span> question avec filtre d'âge · dernière tentative de chaque cellule</p>
    </div>
    <div class="right">
      <div class="card">
        <h2>Cause des échecs</h2>
        <p>Le calcul de l'âge : âge à une date de référence (C02, C08, C09, C11), âge au moment de la commande (C10), et les questions combinées avec l'âge (C15–C19).</p>
        <p class="small">Échecs par modèle : gpt-oss-20b {fails[bt.M20]}, qwen {fails[bt.QWEN]}, north-mini {fails[bt.NORTH]}, dots {fails[bt.DOTS]}, modèle du jour {fails[bt.DAY]}, gpt-oss-120b {fails[bt.M120]}.</p>
      </div>
      <div class="card">
        <h2>Prix datés des routes payantes</h2>
        <table class="prices"><thead><tr><th>Modèle</th><th>2026-12-02<br><span>entrée / sortie</span></th><th>kit 2026-10-05</th></tr></thead>
        <tbody>{price_rows}</tbody></table>
        <p class="small">USD HT par million de tokens · Groq Developer · source console.groq.com/docs/models</p>
      </div>
    </div>
  </div>
  <footer>Sources : td1/traces-td1.csv (5 modèles, réel, 21/10/2026) · td3/traces-day-model.csv (rejoué, run du 2026-09-25) · td1/reference-td1.csv · td3/day-prices.csv</footer>
</section>"""

# ------------------------------------------------------------------ slide 2
def bar(key, label, sub):
    plan = plans[key]
    r = sum(p["result"] == "right" for p in plan.values())
    w = sum(p["result"] == "wrong" for p in plan.values())
    n = sum(p["result"] == "no answer" for p in plan.values())
    segs = "".join(f'<div class="seg {cls}" style="flex:{v}">{v if v else ""}</div>'
                   for cls, v in (("ok", r), ("ko", w), ("ab", n)) if v)
    return (f'<div class="barrow"><div class="blabel"><b>{label}</b><span>{sub}</span></div>'
            f'<div class="bar">{segs}</div><div class="bnum">{r} / {w} / {n}</div></div>')


def strip(key):
    g = {"right": ("ok", "✓"), "wrong": ("ko", "✗"), "no answer": ("ab", "?")}
    return "".join(f'<td class="c {g[plans[key][c]["result"]][0]}{" agecol" if c in age_set else ""}">'
                   f'{g[plans[key][c]["result"]][1]}</td>' for c in cases)


shared = [s for s, v in c10_values.items() if v is not None and v != reference["C10"]]
slide2 = f"""
<section class="slide">
  <header><span class="num">2 / 3</span><h1>Le vote, avec et sans le modèle du jour</h1>
  <p class="lead">Un consensus n'est pas une preuve : sur C10, trois modèles s'accordent sur la même valeur fausse, et le vote l'accepte.</p></header>
  <div class="cols">
    <div class="left">
      <h2 class="sec">Décisions du vote sur les 20 questions <span>justes / faux / sans réponse</span></h2>
      {bar("L4", "2-de-3 du TD 2", "gpt-oss-120b, north-mini, qwen")}
      {bar("L5", "2-de-3 du jour", "gpt-oss-120b, gpt-oss-20b, modèle du jour")}
      {bar("L7", "3-de-5 du TD 2", "les 5 modèles du TD 1")}
      <table class="grid strip">
        <thead><tr><th class="model corner">Question C…</th>{head}</tr></thead>
        <tbody><tr><th class="model"><span class="mname">sans modèle du jour</span><span class="route">2-de-3 TD 2</span></th>{strip("L4")}</tr>
        <tr><th class="model"><span class="mname">avec modèle du jour</span><span class="route">2-de-3 du jour</span></th>{strip("L5")}</tr></tbody>
      </table>
      <p class="legend"><span class="sw ok">✓</span> consensus juste <span class="sw ko">✗</span> consensus faux <span class="sw ab">?</span> abstention : aucune valeur n'atteint k = 2 · un membre sans valeur reste dans n et ne vote pas · une abstention n'est pas une erreur détectée</p>
    </div>
    <div class="right">
      <div class="card alert">
        <h2>Le consensus faux de C10</h2>
        <p>Âge au moment de la commande. Référence : <b>{cents(reference["C10"])}</b> centimes.</p>
        <p>{", ".join(shared)} renvoient tous <b>{cents(c10_values["north-mini-code:free"])}</b> : la même erreur de logique, écrite trois fois. {C10["lines_missed"]} lignes de commande sur {C10["lines_ref"]} sont manquées, soit {cents(reference["C10"] - c10_values["north-mini-code:free"])} centimes.</p>
        <p>Cette valeur gagne le 2-de-3 <b>et</b> le 3-de-5. Avec le modèle du jour, le panel est juste (3 votes), mais seulement parce que ce modèle a juste sur C10 : le vote ne corrige pas l'âge.</p>
      </div>
      <div class="card good">
        <h2>Ce qui l'aurait détecté, sans vote ni référence</h2>
        <p><b>Fixture de bord</b> : un client inventé, né le 2000-06-15. La valeur attendue par construction est {C10["fixture_expected"]} centimes ; les trois requêtes d'accord donnent {C10["fixture_shared"]}.</p>
        <p><b>Invariant de partition</b> : le filtre d'âge sommé sur les âges 0 à 130 doit redonner toutes les commandes, {cents(C10["invariant_all"])} centimes ; le filtre partagé donne {cents(C10["invariant_shared"])}.</p>
      </div>
    </div>
  </div>
  <footer>Sources : vote_k_sur_n (kit/skeleton-multi-llm-en.py) sur td1/traces-td1.csv + td3/traces-day-model.csv (rejoué) · td3/configuration-table-td3.csv lignes L4, L5, L7 · td2/B-consensus/td2-wrong-consensus-run.txt (fixture : données inventées, construites pour le test)</footer>
</section>"""

# ------------------------------------------------------------------ slide 3
def money(x):
    return "N/A" if x is None else bt.fmt(x)


def crow(key, label, note="", rec=False):
    part, tot = total(key)
    calls_pq = pq[key]
    if calls_pq == "N/A":
        calls_pq = f'N/A <span class="small">(partie connue ≥ {bt.fmt(l5_known_pq)})</span>' if key == "L5" else "N/A"
    tot_txt = money(tot) if tot is not None else "N/A"
    return (f'<tr class="{"rec" if rec else ""}"><td><b>{label}</b><span class="sub">{note}</span></td>'
            f'<td class="num">{table[key]["actual_spend_usd_ex_tax"]}</td><td class="num">{calls_pq}</td>'
            f'<td class="num">{wrong[key]} sur 20</td><td class="num">{noans[key]} sur 20</td>'
            f'<td class="num tot">{tot_txt}</td></tr>')


slide3 = f"""
<section class="slide">
  <header><span class="num">3 / 3</span><h1>Recommandation pour un tableau de bord interne : la règle de routage (L6)</h1>
  <p class="lead">Cas d'usage : les chiffres de vente lus par l'équipe commerciale, ni montrés à un client ni payés. Coût d'une erreur <b>E = 100 USD</b> (2 h d'analyste à 50 USD) ; coût d'une abstention <b>A = 12.50 USD</b> (15 min de SQL écrit à la main). Ce sont des hypothèses du sous-groupe, pas des mesures.</p></header>
  <div class="cols">
    <div class="left">
      <table class="cost">
        <thead><tr><th>Configuration</th><th>Dépense réelle<br><span>USD / question</span></th><th>Équivalent API<br><span>USD HT / question · prix 2026-12-02</span></th><th>Faux</th><th>Sans réponse</th><th>Total<br><span>USD / question</span></th></tr></thead>
        <tbody>
          {crow("L6", "L6 règle de routage", "sans âge → gpt-oss-20b · âge → gpt-oss-120b", rec=True)}
          {crow("L2", "L2 gpt-oss-120b seul")}
          {crow("L1", "L1 gpt-oss-20b seul")}
          {crow("L5", "L5 2-de-3 du jour", "le modèle du jour n'a aucun point d'accès")}
        </tbody>
      </table>
      <p class="formula">Total = appels / question + (faux / 20) × E + (sans réponse / 20) × A · la dépense réelle (plans gratuits, preuve dans le tableau) et l'équivalent API ne s'additionnent jamais.</p>
      <div class="card check">
        <h2>Le contrôle qui accompagne L6</h2>
        <p>Le SQL s'exécute en lecture seule dans le bac à sable, et le résultat doit être un entier. Sur chaque question d'âge, la fixture de bord et l'invariant de partition s'appliquent aussi. Tout échec devient une abstention, traitée par un analyste. Pour un chiffre client ou un paiement, il faudrait un quorum ou la requête de référence avec une revue humaine.</p>
      </div>
    </div>
    <div class="right">
      <div class="kpi"><span class="k">Point de bascule L1 / L6</span><span class="v">E* = {bt.fmt(e_star.quantize(Decimal("0.00001")))} USD</span>
        <span class="t">En dessous, gpt-oss-20b seul coûte moins ; au-dessus, la règle L6. Avec E = 100 USD, nous sommes très au-dessus. Entre L2 et L6 (0 faux chacun), c'est le prix qui bouge : L2 ne gagne que si le prix de gpt-oss-20b est multiplié par {factor:.2f}.</span></div>
      <div class="kpi"><span class="k">Intervalle à 95 % (Wilson, n = 20)</span><span class="v">0 faux sur 20 → {pct(lo0)} à {pct(hi0)}</span>
        <span class="t">À la borne haute, les erreurs de L6 coûteraient {bt.fmt((Decimal(str(round(hi0, 4))) * E).quantize(Decimal("0.01")))} USD par question, plus que L1 observé (10 USD, 2 sur 20 : {pct(lo2)} à {pct(hi2)}). C'est le contrôle qui tient la décision, pas le 0 sur 20 seul.</span></div>
      <div class="kpi"><span class="k">Cas modifié : gpt-oss-120b retiré</span><span class="v">L6 → {bt.fmt(l6_mod_total)} USD / question</span>
        <span class="t">L6 s'abstient sur les 10 questions d'âge. Le retrait coûte {bt.fmt(withdrawal)} USD par question ; la recommandation reste L6.</span></div>
    </div>
  </div>
  <footer><b>Ce que ce travail ne couvre pas</b> : 20 questions, une exécution chacune, pas tirées du trafic réel ; des références qui n'existent que sur ce banc ; une règle écrite et testée sur les mêmes questions ; le modèle du jour rejoué ; E et A supposés ; des coûts en équivalent API, pas une dépense. Chaque chiffre est relié à sa preuve dans td3/slide3-sources.md.</footer>
</section>"""

CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif; color: #191919; background: #fff; }
.slide { width: 1280px; height: 720px; padding: 34px 44px 0; position: relative; overflow: hidden; page-break-after: always; display: flex; flex-direction: column; }
.slide:last-child { page-break-after: auto; }
header { border-bottom: 2px solid #0b3d6e; padding-bottom: 12px; margin-bottom: 16px; position: relative; }
header .num { position: absolute; right: 0; top: 4px; font-size: 13px; color: #666; font-weight: 600; letter-spacing: .5px; }
h1 { font-size: 27px; color: #0b3d6e; font-weight: 700; padding-right: 70px; line-height: 1.2; }
.lead { font-size: 15.5px; color: #333; margin-top: 7px; line-height: 1.4; }
.lead b { color: #0b3d6e; }
.cols { display: flex; gap: 26px; flex: 1; min-height: 0; }
.left { flex: 1.72; min-width: 0; }
.right { flex: 1; display: flex; flex-direction: column; gap: 12px; }
h2 { font-size: 15px; color: #0b3d6e; margin-bottom: 6px; }
h2.sec { font-size: 15px; margin-bottom: 10px; } h2.sec span { font-weight: 400; color: #666; font-size: 13px; margin-left: 6px; }
.card { border: 1px solid rgba(11,11,11,.10); border-left: 4px solid #0b3d6e; border-radius: 6px; padding: 11px 14px; background: #f7f9fb; }
.card p { font-size: 13.2px; line-height: 1.42; margin-top: 4px; }
.card.alert { border-left-color: #dc3c3d; background: #fdf4f4; }
.card.good { border-left-color: #0aac23; background: #f3faf4; }
.card.check { margin-top: 16px; border-left-color: #0aac23; background: #f3faf4; }
.small { font-size: 12px !important; color: #555; }
table.grid { border-collapse: separate; border-spacing: 2px; width: 100%; table-layout: fixed; }
table.grid th, table.grid td { text-align: center; font-size: 12px; }
table.grid thead th { color: #666; font-weight: 600; padding-bottom: 1px; }
table.grid thead th.age { color: #0b3d6e; font-weight: 800; }
table.grid tr.band th { font-size: 9.5px; height: 12px; color: #0b3d6e; font-weight: 700; }
table.grid tr.band th.age { border-top: 3px solid #0b3d6e; }
table.grid th.model { width: 176px; text-align: left; padding-right: 6px; }
table.grid th.corner { font-weight: 400; color: #999; font-size: 11px; }
.mname { display: block; font-size: 13px; color: #191919; font-weight: 600; }
.route { display: block; font-size: 10.5px; color: #777; font-weight: 400; }
td.c { height: 46px; border-radius: 4px; color: #fff; font-weight: 700; font-size: 17px; }
td.c.ok { background: #0aac23; }
td.c.ko { background: #dc3c3d; }
td.c.na { background: #d9dde2; color: #333; }
td.c.ab { background: #fbb315; color: #0b0b0b; }
td.c.agecol { box-shadow: inset 0 0 0 2px rgba(11,61,110,.0); }
td.score { width: 58px; font-size: 13px; color: #333; }
td.score b { font-size: 16px; color: #0b3d6e; }
.legend { font-size: 11.5px; color: #555; margin-top: 9px; line-height: 1.6; }
.sw { display: inline-block; width: 17px; height: 17px; border-radius: 3px; text-align: center; color: #fff; font-weight: 700; font-size: 11.5px; line-height: 17px; margin: 0 3px 0 8px; vertical-align: -3px; }
.sw.ok { background: #0aac23; } .sw.ko { background: #dc3c3d; } .sw.na { background: #d9dde2; color: #333; } .sw.ab { background: #fbb315; color: #0b0b0b; }
.agekey { display: inline-block; width: 18px; height: 0; border-top: 3px solid #0b3d6e; margin: 0 4px 0 8px; vertical-align: 3px; }
table.prices { width: 100%; border-collapse: collapse; font-size: 12.5px; margin-top: 4px; }
table.prices th { text-align: left; font-size: 11.5px; color: #666; font-weight: 600; border-bottom: 1px solid #c2c2c2; padding: 3px 4px; }
table.prices th span { font-weight: 400; }
table.prices td { padding: 4px 4px; border-bottom: 1px solid #e7e7e7; }
table.prices td.num { font-variant-numeric: tabular-nums; white-space: nowrap; }
table.prices td.upd { font-weight: 700; color: #0b3d6e; }
table.prices td.old { color: #888; text-decoration: line-through; }
table.prices td.na-txt { color: #666; font-size: 11.5px; }
.barrow { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.blabel { width: 200px; font-size: 13.5px; } .blabel span { display: block; font-size: 11px; color: #777; }
.bar { flex: 1; display: flex; gap: 2px; height: 40px; }
.seg { display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 700; font-size: 15px; border-radius: 4px; }
.seg.ok { background: #0aac23; } .seg.ko { background: #dc3c3d; } .seg.ab { background: #fbb315; color: #0b0b0b; }
.bnum { width: 82px; font-size: 13px; color: #333; font-variant-numeric: tabular-nums; text-align: right; }
table.strip { margin-top: 22px; }
table.strip td.c { height: 44px; font-size: 16px; }
table.cost { width: 100%; border-collapse: collapse; font-size: 14.5px; }
table.cost th { text-align: left; font-size: 12.5px; color: #333; background: #eaf1f8; padding: 7px 8px; border-bottom: 2px solid #0b3d6e; vertical-align: bottom; }
table.cost th span { font-weight: 400; color: #666; font-size: 10.5px; }
table.cost td { padding: 10px 8px; border-bottom: 1px solid #e7e7e7; vertical-align: top; }
table.cost td.num { font-variant-numeric: tabular-nums; white-space: nowrap; }
table.cost td .sub { display: block; font-size: 11px; color: #777; }
table.cost td .small { font-size: 10.5px !important; }
table.cost tr.rec td { background: #f3faf4; }
table.cost tr.rec td:first-child { border-left: 4px solid #0aac23; }
table.cost td.tot { font-weight: 700; color: #0b3d6e; }
.formula { font-size: 11.5px; color: #555; margin-top: 8px; line-height: 1.45; }
.kpi { border: 1px solid rgba(11,11,11,.10); border-radius: 6px; padding: 10px 14px; background: #f7f9fb; }
.kpi .k { display: block; font-size: 12px; color: #666; font-weight: 600; text-transform: uppercase; letter-spacing: .4px; }
.kpi .v { display: block; font-size: 21px; color: #0b3d6e; font-weight: 700; margin: 2px 0 3px; }
.kpi .t { display: block; font-size: 12.4px; color: #333; line-height: 1.4; }
.contrast { display: flex; gap: 14px; margin-top: 12px; }
.contrast div { flex: 1; border: 1px solid rgba(11,11,11,.10); border-radius: 6px; padding: 8px 12px; font-size: 13px; color: #333; background: #f7f9fb; }
.contrast .big { display: block; font-size: 22px; font-weight: 700; color: #0a7d1c; }
.contrast .big.bad { color: #b42d2e; }
footer { margin: auto -44px 0; padding: 9px 44px 11px; font-size: 11px; color: #666; background: #f2f4f7; border-top: 1px solid #e1e5ea; line-height: 1.45; }
footer b { color: #333; }
"""

page = (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>TD 3 · DIA6-G1 · trois slides</title>'
        f'<style>{CSS}</style></head><body>{slide1}{slide2}{slide3}</body></html>')
OUT.write_text(page, encoding="utf-8")

assert no_age_all_right and fails_on_age == total_fails, "the age statement of slide 1 no longer holds"
print(f"written: {OUT.relative_to(REPO).as_posix()}")
print(f"slide 1: {total_fails} failures, {fails_on_age} on age; slide 3: L6 total {money(total('L6')[1])}, "
      f"E* {bt.fmt(e_star)}, factor {factor:.4f}, Wilson 0/20 {pct(lo0)}-{pct(hi0)}, withdrawal {bt.fmt(withdrawal)}")
