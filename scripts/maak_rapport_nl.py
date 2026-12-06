"""Maakt een Nederlands, zelfstandig HTML-rapport van een MMM-run.

Alle tekst en alle getallen komen uit de uitvoer van de run (results.json, diagnostics, cross-validation,
budget, experimentplan). Er staat geen demo-specifieke tekst in dit script. Oordelen komen uit regels
(zie `oordeel()` en `aandachtspunten()`), zodat het rapport ook voor andere data klopt.

Gebruik:
  .venv-mmm/bin/python -I scripts/maak_rapport_nl.py [--werkmap mmm-workspace] [--run RUN_ID] [--uit BESTAND]

Zonder --run neemt het script de nieuwste run op alle data (geen achtergehouden weken, geen cv-fold).
Optionele extra's in de werkmap:
  bekende_roas.json                      alleen voor demodata: {"kanaal": bekende ROAS}
  budget/<run>/rapport_notities.json     {"budget": "extra toelichting"}
"""
import argparse
import glob
import json
import math
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--werkmap", default="mmm-workspace")
ap.add_argument("--run")
ap.add_argument("--uit")
args = ap.parse_args()

WM = Path(args.werkmap)
if not WM.is_absolute():
    WM = ROOT / WM


def lees(pad):
    pad = Path(pad)
    return json.load(open(pad)) if pad.exists() else None


# ---------- run kiezen ----------
def kies_run():
    kand = []
    for f in glob.glob(str(WM / "runs/*/results.json")):
        r = json.load(open(f))
        naam = Path(f).parent.name
        if r.get("window", {}).get("n_holdout", 0) == 0 and "_cv_" not in naam and "cv_fold" not in naam:
            kand.append((r.get("created_at", ""), naam))
    if not kand:
        sys.exit("Geen run op alle data gevonden in " + str(WM / "runs") + ". Draai eerst /mmm-fit.")
    return sorted(kand)[-1][1]


RUN = args.run or kies_run()
d = lees(WM / f"runs/{RUN}/results.json")
if d is None:
    sys.exit(f"Run {RUN} niet gevonden in {WM / 'runs'}")
OUT = Path(args.uit) if args.uit else WM / "reports/rapport_nl.html"

spec = yaml.safe_load(open(WM / "spec.yaml")) if (WM / "spec.yaml").exists() else {}
BEDRIJF = spec.get("company_name", "")
audit = lees(WM / "audit/audit.json") or {}
cvs = sorted(glob.glob(str(WM / "cv/*/cv_summary.json")))
cv = json.load(open(cvs[-1])) if cvs else None
comp = lees(WM / "comparison/comparison.json")
bud = lees(WM / f"budget/{RUN}/scenarios.json")
bud_notitie = (lees(WM / f"budget/{RUN}/rapport_notities.json") or {}).get("budget")
road = lees(WM / "experiments/roadmap.json")
testplannen = sorted(glob.glob(str(WM / "experiments/testplan_*.md")))
BEKEND = lees(WM / "bekende_roas.json") or {}

S, CH, cs = d["series"], d["channels"], d["channel_summary"]
dg, bl = d["diagnostics"], d["baseline_share"]
KLEUR = ["#2a6fdb", "#e8643a", "#1fae7a", "#8a5cd6", "#d9a21b", "#d6428f", "#3aa6c8", "#7a8a3a"]
COL = {c: KLEUR[i % len(KLEUR)] for i, c in enumerate(CH)}
COL["baseline"] = "#a3a39c"
LAB = {c["column"]: c.get("label", c["column"]) for c in spec.get("channels", [])}
for c in CH:
    LAB.setdefault(c, c)
EENHEID = d.get("target_label") or "EUR"


# ---------- opmaak ----------
def nl(x, n=2):
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def eur(x):
    return "€ " + nl(x, 0)


def kort(v):
    if abs(v) >= 1e6:
        return f"{nl(v / 1e6, 1 if v % 1e6 else 0)}M"
    if abs(v) >= 1e3:
        return f"{nl(v / 1e3, 0)}k"
    return nl(v, 0)


def mooie_stap(bereik, doel=4):
    ruw = bereik / doel
    macht = 10 ** math.floor(math.log10(ruw))
    for m in (1, 2, 5, 10):
        if ruw <= m * macht:
            return m * macht
    return 10 * macht


def schaal(v, a, b, lo, hi):
    return lo + (v - a) / (b - a) * (hi - lo)


def breedte(r):
    return (r["p95"] - r["p05"]) / r["mean"] if r["mean"] else float("inf")


def zeker(r, kanaal=None):
    b = breedte(r)
    if kanaal in oneens:
        return "modellen oneens: eerst testen"
    return "smal: betrouwbaar" if b < 0.35 else ("redelijk" if b < 0.6 else "breed: onzeker")


# ---------- oordeel (regels) ----------
rhat_ok = dg["max_rhat"] <= 1.01
ess_ok = dg["min_ess"] >= 400
div_ok = dg["divergences"] == 0
reken_ok = rhat_ok and ess_ok and div_ok

cv_r2 = cv_mape = None
if cv:
    cv_r2 = sum(f["r2_holdout"] for f in cv["folds"]) / len(cv["folds"])
    cv_mape = sum(f["mape_holdout"] for f in cv["folds"]) / len(cv["folds"])
    cv_gap = sum(f["r2_train"] - f["r2_holdout"] for f in cv["folds"]) / len(cv["folds"])


def regex_audit(patroon):
    for w in audit.get("warnings", []):
        m = re.search(patroon, w)
        if m:
            return m
    return None


m_obs = regex_audit(r"Roughly ([\d.]+) observations per parameter \((\d+) obs, ~(\d+) params\)")
obs_per_par = float(m_obs.group(1)) if m_obs else None
m_uitschieter = regex_audit(r"(\d+) target periods beyond [\d.]+ sd: \[(.*?)\]")
weinig_variatie = [m.group(1) for w in audit.get("warnings", []) for m in [re.search(r"'(\w+)' barely varies", w)] if m]
oneens = []
if comp and len(comp.get("models", [])) > 1:
    oneens = [c for c, v in comp["channels"].items() if v.get("agreement") == "disagree"]
breed = [c for c in CH if breedte(cs[c]["roas"]) >= 0.6]


def aandachtspunten():
    """(kort, uitleg) per punt dat het oordeel naar oranje trekt."""
    p = []
    if cv is None:
        p.append(("Geen test op ongeziene weken", "De cross-validation is nog niet gedraaid (<code>scripts/cv_time_slice.py</code>). Zonder die test weten we niet of het model weken voorspelt die het niet kende."))
    for c in breed:
        r = cs[c]["roas"]
        p.append((f"{LAB[c]}: breed interval",
                  f"Het 90%-interval van {LAB[c]} loopt van {nl(r['p05'],1)} tot {nl(r['p95'],1)} euro per euro, bij een besteding van {eur(cs[c]['spend'])}. De data bepaalt dit kanaal niet scherp. Neem de richting over, het getal niet letterlijk."))
    if bl["mean"] < 0.35:
        p.append(("Lage basisomzet", f"Het model rekent maar {nl(bl['mean']*100,0)}% tot de basisomzet (90% zeker tussen {nl(bl['p05']*100,0)}% en {nl(bl['p95']*100,0)}%). Bij een gevestigd merk is dat aan de lage kant: een andere factor (prijs, distributie, een actie) kan dan ten onrechte aan media worden toegeschreven."))
    if bl["mean"] > 0.9:
        p.append(("Media verklaart bijna niets", f"Het model rekent {nl(bl['mean']*100,0)}% tot de basisomzet. Media lijkt dan nauwelijks effect te hebben, of het model kan het effect niet van het seizoen scheiden."))
    if obs_per_par is not None and obs_per_par < 10:
        p.append(("Weinig data voor veel onbekenden", f"{m_obs.group(2)} weken voor ongeveer {m_obs.group(3)} te schatten waarden ({nl(obs_per_par,1)} weken per waarde, minder dan 10). Het model leunt daardoor deels op de aannames vooraf (priors)."))
    if oneens:
        p.append(("Modellen zijn het oneens", f"Een tweede model kwam voor {', '.join(LAB.get(c, c) for c in oneens)} op een duidelijk ander rendement uit. Doe geen grote verschuivingen op dit kanaal zonder eerst een test."))
    return p


punten = aandachtspunten()
if not reken_ok or (cv and cv_gap > 0.2):
    OORDEEL = ("rood", "Niet betrouwbaar")
elif punten:
    OORDEEL = ("oranje", "Bruikbaar, met kanttekeningen")
else:
    OORDEEL = ("groen", "Betrouwbaar")
OORDEEL_KLEUR = {"rood": "#b3261e", "oranje": "#b4540f", "groen": "#16805a"}[OORDEEL[0]]


# ---------- grafieken ----------
def as_x(n, L, R, W, T, H, B, ymin, ymax, stap, fmt):
    grid = ""
    t = math.ceil(ymin / stap) * stap
    while t < ymax:
        yy = schaal(t, ymin, ymax, H - B, T)
        grid += f'<line x1="{L}" x2="{W-R}" y1="{yy:.1f}" y2="{yy:.1f}" class="g"/><text x="{L-6}" y="{yy+4:.1f}" text-anchor="end" class="t">{fmt(t)}</text>'
        t += stap
    stap_x = max(1, n // 8)
    for i in range(0, n, stap_x):
        xx = schaal(i, 0, n - 1, L, W - R)
        grid += f'<text x="{xx:.1f}" y="{H-8}" text-anchor="middle" class="t">{S["dates"][i][:7]}</text>'
    return grid


def lijngrafiek():
    W, H, L, R, T, B = 900, 300, 60, 15, 15, 30
    n = len(S["actual"])
    ymin = min(min(S["expected_p05"]), min(S["actual"])) * 0.97
    ymax = max(max(S["expected_p95"]), max(S["actual"])) * 1.02

    def x(i): return schaal(i, 0, n - 1, L, W - R)
    def y(v): return schaal(v, ymin, ymax, H - B, T)

    band = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(S["expected_p95"])) + " " + \
           " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in reversed(list(enumerate(S["expected_p05"]))))
    act = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(S["actual"]))
    mod = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(S["expected_mean"]))
    grid = as_x(n, L, R, W, T, H, B, ymin, ymax, mooie_stap(ymax - ymin), kort)
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Werkelijke tegen verwachte waarde">{grid}'
            f'<polygon points="{band}" fill="#2a6fdb" opacity=".18"/>'
            f'<polyline points="{mod}" fill="none" stroke="#2a6fdb" stroke-width="1.8"/>'
            f'<polyline points="{act}" fill="none" stroke="#1b1b18" stroke-width="1.4"/></svg>')


def stapelgrafiek():
    W, H, L, R, T, B = 900, 300, 60, 15, 15, 30
    n = len(S["actual"])
    lagen = [("baseline", S["baseline"])] + [(c, S["contributions"][c]) for c in CH]
    ymax = max(sum(laag[1][i] for laag in lagen) for i in range(n)) * 1.03

    def x(i): return schaal(i, 0, n - 1, L, W - R)
    def y(v): return schaal(v, 0, ymax, H - B, T)

    onder = [0] * n
    uit = ""
    for naam, w in lagen:
        boven = [onder[i] + w[i] for i in range(n)]
        pts = " ".join(f"{x(i):.1f},{y(boven[i]):.1f}" for i in range(n)) + " " + \
              " ".join(f"{x(i):.1f},{y(onder[i]):.1f}" for i in reversed(range(n)))
        uit += f'<polygon points="{pts}" fill="{COL[naam]}" opacity=".9"/>'
        onder = boven
    grid = as_x(n, L, R, W, T, H, B, 0, ymax, mooie_stap(ymax), kort)
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Opbouw van de uitkomst per bron">{grid}{uit}</svg>'


def roas_grafiek():
    H0 = 55
    W, L, R = 900, 140, 30
    H = 40 + H0 * len(CH) + 20
    top = max([cs[c]["roas"]["p95"] for c in CH] + [BEKEND.get(c, 0) for c in CH])
    stap = mooie_stap(top * 1.1)
    xmax = math.ceil(top * 1.1 / stap) * stap

    def x(v): return schaal(v, 0, xmax, L, W - R)

    uit = ""
    t = 0
    while t <= xmax + 1e-9:
        uit += f'<line x1="{x(t)}" x2="{x(t)}" y1="10" y2="{H-30}" class="g"/><text x="{x(t)}" y="{H-12}" text-anchor="middle" class="t">{nl(t, 0 if stap >= 1 else 1)}</text>'
        t += stap
    for k, c in enumerate(CH):
        yy = 35 + k * H0
        r = cs[c]["roas"]
        uit += (f'<text x="{L-10}" y="{yy+4}" text-anchor="end" class="l">{LAB[c]}</text>'
                f'<line x1="{x(r["p05"])}" x2="{x(r["p95"])}" y1="{yy}" y2="{yy}" stroke="{COL[c]}" stroke-width="7" stroke-linecap="round" opacity=".5"/>'
                f'<circle cx="{x(r["mean"])}" cy="{yy}" r="6" fill="{COL[c]}"/>')
        if c in BEKEND:
            uit += f'<path d="M{x(BEKEND[c])} {yy-14} l6 8 l-6 8 l-6 -8 z" fill="#1b1b18"/>'
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="ROAS per kanaal met 90%-interval">{uit}</svg>'


def curvegrafiek(c):
    W, H, L, R, T, B = 280, 190, 48, 10, 10, 28
    cu = d["curves"]
    m = cu["multipliers"]
    ch = cu["channels"][c]
    sp, mean, lo, hi = ch["spend"], ch["mean"], ch["p05"], ch["p95"]
    xmax, ymax = max(sp), max(hi) * 1.05

    def x(v): return schaal(v, 0, xmax, L, W - R)
    def y(v): return schaal(v, 0, ymax, H - B, T)

    band = " ".join(f"{x(sp[i]):.1f},{y(hi[i]):.1f}" for i in range(len(sp))) + " " + \
           " ".join(f"{x(sp[i]):.1f},{y(lo[i]):.1f}" for i in reversed(range(len(sp))))
    lijn = " ".join(f"{x(sp[i]):.1f},{y(mean[i]):.1f}" for i in range(len(sp)))
    i1 = m.index(1.0)
    stap = mooie_stap(ymax, 3)
    grid = ""
    t = stap
    while t < ymax:
        grid += f'<line x1="{L}" x2="{W-R}" y1="{y(t):.1f}" y2="{y(t):.1f}" class="g"/><text x="{L-5}" y="{y(t)+4:.1f}" text-anchor="end" class="t">{kort(t)}</text>'
        t += stap
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Responscurve {LAB[c]}">{grid}'
            f'<polygon points="{band}" fill="{COL[c]}" opacity=".2"/>'
            f'<polyline points="{lijn}" fill="none" stroke="{COL[c]}" stroke-width="2.2"/>'
            f'<circle cx="{x(sp[i1]):.1f}" cy="{y(mean[i1]):.1f}" r="5" fill="#1b1b18"/>'
            f'<text x="{(L+W-R)/2}" y="{H-6}" text-anchor="middle" class="t">besteding over de periode</text></svg>')


# ---------- blokken ----------
def legenda(items):
    return '<div class="leg">' + "".join(f'<span><i style="background:{k}"></i>{t}</span>' for k, t in items) + "</div>"



kanaal_rijen = ""
for c in CH:
    r, mr, sh = cs[c]["roas"], cs[c]["mroas"], cs[c]["share"]
    kol_bekend = ""
    if BEKEND:
        if c in BEKEND:
            erin = r["p05"] <= BEKEND[c] <= r["p95"]
            kol_bekend = f"<td>{nl(BEKEND[c],1)} {'✓' if erin else '✗'}</td>"
        else:
            kol_bekend = "<td>–</td>"
    kanaal_rijen += (f"<tr><td><i style='background:{COL[c]}'></i>{LAB[c]}</td><td>{eur(cs[c]['spend'])}</td>"
                     f"<td>{nl(sh['mean']*100,0)}%</td><td><b>{nl(r['mean'])}</b><br><small>{nl(r['p05'])} – {nl(r['p95'])}</small></td>"
                     f"<td>{zeker(r, c)}</td><td>{nl(mr['mean'])}</td>{kol_bekend}</tr>")
kop_bekend = "<th>Bekend (demodata)</th>" if BEKEND else ""

op_breedte = sorted(CH, key=lambda c: breedte(cs[c]["roas"]))
beste, onzekerste = op_breedte[0], op_breedte[-1]

# hero
hero_extra = f"Het best bepaald is <b>{LAB[beste]}</b> (ROAS {nl(cs[beste]['roas']['mean'])}, 90% zeker tussen {nl(cs[beste]['roas']['p05'])} en {nl(cs[beste]['roas']['p95'])}). Het onzekerst is <b>{LAB[onzekerste]}</b> ({nl(cs[onzekerste]['roas']['mean'])}, tussen {nl(cs[onzekerste]['roas']['p05'])} en {nl(cs[onzekerste]['roas']['p95'])})."
if OORDEEL[0] == "rood":
    redenen = []
    if not rhat_ok:
        redenen.append("de rekenrondes komen niet op hetzelfde uit")
    if not ess_ok:
        redenen.append("er zijn te weinig bruikbare trekkingen")
    if not div_ok:
        redenen.append("het rekenwerk vloog ergens uit de bocht")
    if cv and cv_gap > 0.2:
        redenen.append("het model voorspelt ongeziene weken veel slechter dan de weken waarop het getraind is")
    hero_oordeel = "<b>Gebruik deze uitkomsten niet om budget op te baseren,</b> omdat " + "; ".join(redenen) + "."
elif OORDEEL[0] == "oranje":
    hero_oordeel = f"<b>Het rekenwerk is in orde, maar er zijn {len(punten)} aandachtspunt{'en' if len(punten) != 1 else ''}</b> (zie sectie 6): " + "; ".join(k.lower() if i else k for i, (k, _) in enumerate(punten)) + "."
else:
    hero_oordeel = "<b>Het rekenwerk is in orde en er zijn geen aandachtspunten gevonden.</b>"
if cv:
    hero_cv = f"Op weken die het model niet kende zit het gemiddeld {nl(cv_mape*100,1)}% ernaast (R² {nl(cv_r2,3)})."
else:
    hero_cv = "Er is nog geen test op ongeziene weken gedaan."

kpis = "".join(
    f'<div class="kpi"><b>{nl(cs[c]["roas"]["mean"])}</b><span>euro per euro {LAB[c]}{" (breed interval)" if c in breed else ""}</span></div>'
    for c in CH[:5]
) + f'<div class="kpi"><b>{nl(bl["mean"]*100,0)}%</b><span>van de uitkomst komt niet van deze media</span></div>'

# betrouwbaarheid
cv_blok = ""
if cv:
    folds = "".join(f"<tr><td>{f['fold']}</td><td>{f['test_start']} – {f['test_end']}</td><td>{nl(f['r2_holdout'],3)}</td><td>{nl(f['mape_holdout']*100,1)}%</td></tr>" for f in cv["folds"])
    zin = ("De scores op de achtergehouden weken zijn net zo goed als op de trainingsweken, dus het model onthoudt de data niet uit het hoofd."
           if cv_gap <= 0.05 else
           f"De scores op de achtergehouden weken zijn gemiddeld {nl(cv_gap,2)} R²-punt lager dan op de trainingsweken. Dat wijst op overfitting (het model past te goed op de data waarop het is getraind).")
    cv_blok = f"""<h3>Voorspellen van weken die het model niet kende</h3>
<p>Time-slice cross-validation: steeds de laatste {cv['horizon']} weken achterhouden, het model op de weken ervoor trainen en dan de achtergehouden weken voorspellen. <b>R²</b> is het aandeel van de schommelingen dat het model verklaart (1 is perfect). <b>MAPE</b> is de gemiddelde procentuele afwijking.</p>
<div class="card"><table><tr><th>Ronde</th><th>Voorspelde weken</th><th>R²</th><th>MAPE</th></tr>{folds}</table>
<p><small>Gemiddeld R² {nl(cv_r2,3)}, MAPE {nl(cv_mape*100,1)}%. {zin}</small></p></div>"""
else:
    cv_blok = "<h3>Voorspellen van weken die het model niet kende</h3><p>Nog niet gedaan. Draai <code>scripts/cv_time_slice.py</code>; zonder deze test is dit rapport niet af.</p>"


def vink(ok):
    return f'<td class="{"ok" if ok else "warn"}">'


# aandachtspunten lijst
lijst_punten = "".join(f"<li><b>{k}.</b> {u}</li>" for k, u in punten)
if m_uitschieter:
    lijst_punten += f"<li><b>Afwijkende week(en): {m_uitschieter.group(2).replace(chr(39), '')}.</b> De audit vond {m_uitschieter.group(1)} periode(n) die ver van de rest liggen. Zoek uit of dit een actie, uitval of een fout was; alleen een fout haal je uit de data.</li>"
if weinig_variatie:
    lijst_punten += f"<li><b>Weinig variatie in: {', '.join(weinig_variatie)}.</b> Het effect van deze controlevariabele(n) wordt vooral door de aanname vooraf bepaald. Beschouw het als aanname, niet als uitkomst.</li>"
if not spec.get("experiments"):
    lijst_punten += "<li><b>Geen experimenten.</b> Zonder test waarbij je een kanaal echt uitzet of verandert, heeft het model geen onafhankelijk ankerpunt. De uitkomsten zijn statistische schattingen, geen bewezen oorzaak en gevolg.</li>"
if not lijst_punten:
    lijst_punten = "<li>Geen aandachtspunten gevonden.</li>"

# budget
budget_blok = ""
if bud:
    NAAM = {"small": "Klein", "moderate": "Matig", "large": "Groot", "aggressive": "Ruim"}
    volgorde = [k for k in ("small", "moderate", "large", "aggressive")]
    sc = {x["guardrail"]: x for x in bud["scenarios"] if abs(x["budget_factor"] - 1.0) < 1e-9}
    gr = {g["key"]: g for g in bud["guardrails"]}
    rec = bud["recommendations"].get("1") or bud["recommendations"].get("1.0") or {}
    adv_key = rec.get("guardrail")
    rijen = ""
    for k in volgorde:
        if k not in sc:
            continue
        x = sc[k]
        lo, hi = gr[k]["lo"], gr[k]["hi"]
        naam = f"{NAAM[k]} ({'0 tot 2 keer' if k == 'aggressive' else '±' + str(round((hi - 1) * 100)) + '%'})"
        mark = " <b>← advies</b>" if k == adv_key else ""
        extra = " <small>(buiten wat de data kent)</small>" if x.get("extrapolated") else ""
        rijen += (f"<tr><td>{naam}{mark}{extra}</td><td>+ {eur(x['gain']['mean'])}<br><small>{eur(x['gain']['p05'])} – {eur(x['gain']['p95'])}</small></td>"
                  f"<td>{nl(x['gain_pct_of_outcome']['mean']*100,1)}%</td>"
                  + "".join(f"<td>{x['allocation'][c]['change_pct']*100:+.0f}%</td>".replace(".", ",") for c in CH) + "</tr>")
    kop_kan = "".join(f"<th>{LAB[c]}</th>" for c in CH)
    zinnen = []
    for a, b in zip(volgorde, volgorde[1:]):
        if a in sc and b in sc and sc[a]["gain"]["mean"] > 0:
            zinnen.append(f"van {NAAM[a].lower()} naar {NAAM[b].lower()} komt er {nl((sc[b]['gain']['mean']/sc[a]['gain']['mean']-1)*100,0)}% winst bij")
    afnemend = ("De winst neemt af naarmate je verder gaat: " + "; ".join(zinnen) + ".") if zinnen else ""
    adv_blok = ""
    if adv_key in sc:
        x = sc[adv_key]
        arij = "".join(
            f"<tr><td><i style='background:{COL[c]}'></i>{LAB[c]}</td><td>{eur(x['allocation'][c]['current'])}</td><td>{eur(x['allocation'][c]['new'])}</td>"
            f"<td>{x['allocation'][c]['change_pct']*100:+.0f}%</td><td>{nl(x['allocation'][c]['marginal_return']['mean'])}</td></tr>".replace("+-", "−")
            for c in CH)
        adv_blok = f"""<h3>Het advies: {NAAM[adv_key].lower()} verschuiven</h3>
<div class="card"><table><tr><th>Kanaal</th><th>Nu</th><th>Advies</th><th>Verandering</th><th>Opbrengst volgende euro</th></tr>{arij}</table>
<p><small>&quot;Opbrengst volgende euro&quot; (marginale ROAS) is wat een extra euro na de verschuiving nog oplevert.</small></p></div>"""
    extra_zinnen = []
    if bud.get("disputed"):
        extra_zinnen.append("Betwiste kanalen (waar modellen het oneens over zijn) zijn gehouden op ±10%: " + ", ".join(LAB.get(c, c) for c in bud["disputed"]) + ".")
    if bud_notitie:
        extra_zinnen.append(bud_notitie)
    if adv_key in sc and sc[adv_key].get("extrapolated"):
        extra_zinnen.append("Het advies steunt op de responscurves buiten het bereik van de data voor: " + ", ".join(LAB.get(c, c) for c in sc[adv_key]["extrapolated"]) + ". Test dit eerst.")
    budget_blok = f"""<h2>7. Hoe verdeel je het budget anders?</h2>
<p>Het budgetmodel zoekt uit hoe je <b>dezelfde totale besteding</b> ({eur(bud['current_total'])} over de periode) anders kunt verdelen. Het laat vier stappen zien, van voorzichtig tot ruim, en geeft geen enkele &quot;optimale&quot; verdeling. De winst is de extra uitkomst ten opzichte van nu, met het 90%-interval. {' '.join(extra_zinnen)}</p>
<div class="card"><table>
<tr><th>Hoe ver mag het verschuiven?</th><th>Extra uitkomst (hele periode)</th><th>% van totaal</th>{kop_kan}</tr>
{rijen}</table>
<p><small>{afnemend} Bedragen gelden voor de hele trainingsperiode ({d['window']['n_train']} perioden), niet per jaar.</small></p></div>
{adv_blok}
<p><b>Let op:</b> een &quot;kans dat het beter is&quot; van 100% zegt alleen dat het model zelf geen twijfel heeft. Het zegt niets over de vraag of het model het goed heeft; dat kan alleen een test beantwoorden.{' Er is maar één model gebruikt, dus geen tweede model heeft dit bevestigd.' if not comp else ''}</p>"""

# experimenten
test_blok = ""
if road and road.get("plans"):
    OPZET = {"time_holdout": "uitzetten in de tijd (geen controlegroep)", "geo_holdout": "regiotest (met controlegroep)"}
    rr = ""
    for p in road["plans"]:
        pw = p["power"]
        verw = f"{nl(pw['expected_lift_relative']*100,1)}%" if pw.get("expected_lift_relative") is not None else "–"
        mde = f"{nl(pw['mde_relative']*100,1)}%" if pw["mde_relative"] != float("inf") else "niet te meten"
        rr += (f"<tr><td>{p['rank']}</td><td>{LAB.get(p['channel'], p['channel'])}</td><td>{OPZET.get(p['design'], p['design'])}</td>"
               f"<td>{p['duration_periods']} + {p['pre_period_periods']} voor</td><td>{verw}</td><td>{mde}</td><td>{eur(p['spend_at_risk'])}</td>"
               f"<td>{'ja' if pw.get('powered') else 'nee'}</td></tr>")
    tp = ""
    if testplannen:
        tp = "<p>Uitgewerkt testplan: " + ", ".join(f"<code>{Path(f).name}</code>" for f in testplannen)
        if any("dummy" in open(f, encoding="utf-8").read().lower() for f in testplannen):
            tp += ". <b>De afspraken daarin zijn dummy (verzonnen voor deze demodata), geen echte planning.</b>"
        tp += "</p>"
    zwak = ""
    if any(p["design"] == "time_holdout" for p in road["plans"]):
        zwak = "<p><b>Zwakte van een test in de tijd:</b> er is geen controlegroep. Alles wat in dezelfde weken anders loopt (acties, concurrent, seizoen) zit in de uitkomst. Houd daarom een dagboek bij. Als het kanaal per regio is in te kopen, is een regiotest veel sterker.</p>"
    test_blok = f"""<h2>8. Hoe toets je dit? Experimentplan</h2>
<p>Alle uitkomsten zijn schattingen uit de data. Een test bevestigt of ontkracht ze. <b>Kleinste meetbare effect</b> is de kleinste daling of stijging die de test nog kan zien; ligt het verwachte effect daar ruim boven, dan is de test zinvol.</p>
<div class="card"><table><tr><th>#</th><th>Kanaal</th><th>Opzet</th><th>Weken</th><th>Verwacht effect</th><th>Kleinste meetbare effect</th><th>Omzet op het spel</th><th>Meetbaar?</th></tr>{rr}</table></div>
{zwak}{tp}"""

# volgende stappen
stappen = []
if cv is None:
    stappen.append("Draai de cross-validation (<code>scripts/cv_time_slice.py</code>); zonder die test is het oordeel niet compleet.")
if not bud:
    stappen.append("Draai <code>/mmm-budget</code> voor de budgetscenario's.")
if not road:
    stappen.append("Draai <code>/mmm-experiment-plan</code> om te bepalen welke test het meeste oplevert.")
stappen.append("Laat een ervaren collega de aandachtspunten in sectie 6 beoordelen voordat je een advies doorgeeft.")
stappen.append("Na een test: zet de uitkomst in het model (calibratie), fit opnieuw en draai het budgetadvies opnieuw.")
volgende = "".join(f"<li>{s}</li>" for s in stappen)

curves_blok = ""
if d.get("curves", {}).get("channels"):
    curves_blok = f"""<h2>4. Wat gebeurt er als je meer of minder uitgeeft?</h2>
<p>Dit zijn de <b>responscurves</b>: hoeveel een kanaal oplevert bij een bepaald budget, van niets tot ruim het huidige niveau. De zwarte stip is de huidige besteding. Hoe vlakker de curve bij de stip, hoe minder een extra euro nog oplevert (het kanaal is dan verzadigd).</p>
<div class="curves">{''.join(f'<div class="card"><h3>{LAB[c]}</h3>{curvegrafiek(c)}</div>' for c in CH)}</div>"""

bekend_zin = " De zwarte ruit is de bekende waarde van de demodata (een toets die het model niet kende)." if BEKEND else ""
periode = f"{S['dates'][0]} t/m {S['dates'][-1]}"

html = f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MMM-rapport{' ' + BEDRIJF if BEDRIJF else ''}</title>
<style>
:root{{--ink:#1b1b18;--mut:#6b6b64;--line:#e4e3dc;--bg:#fbfaf6;--card:#fff}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:960px;margin:0 auto;padding:40px 20px 80px}}
h1{{font-size:30px;margin:0 0 4px}}h2{{font-size:21px;margin:44px 0 8px}}h3{{font-size:16px;margin:20px 0 4px}}
.sub{{color:var(--mut);margin:0 0 24px}}
.hero{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px 24px}}
.hero p{{margin:.3em 0}}.oordeel{{display:inline-block;color:#fff;background:{OORDEEL_KLEUR};border-radius:999px;padding:3px 14px;font-weight:600;font-size:14px;margin-bottom:6px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:18px 0 0}}
.kpi{{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:12px 14px}}.kpi b{{font-size:24px;display:block}}.kpi span{{color:var(--mut);font-size:13px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:12px 0}}
svg{{width:100%;height:auto;display:block}}.g{{stroke:var(--line);stroke-width:1}}.t{{fill:var(--mut);font-size:11px}}.l{{fill:var(--ink);font-size:14px}}
table{{width:100%;border-collapse:collapse;font-size:14.5px}}th,td{{text-align:left;padding:8px 8px;border-bottom:1px solid var(--line);vertical-align:top}}th{{color:var(--mut);font-weight:600;font-size:13px}}
small{{color:var(--mut)}}i{{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:7px}}
.leg{{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;color:var(--mut);margin-top:6px}}
.curves{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:10px}}
.ok{{color:#16805a;font-weight:600}}.warn{{color:#b4540f;font-weight:600}}
ul{{padding-left:20px}}li{{margin:.35em 0}}footer{{margin-top:48px;color:var(--mut);font-size:13px}}
</style></head><body><main>
<h1>Wat levert onze marketing op?</h1>
<p class="sub">{BEDRIJF + ' · ' if BEDRIJF else ''}Marketing Mix Model · {d['window']['n_train']} perioden ({periode}) · uitkomst in {EENHEID}</p>

<div class="hero">
<span class="oordeel">{OORDEEL[1]}</span>
<p>{hero_oordeel}</p>
<p>{hero_cv} {hero_extra}</p>
<div class="kpis">{kpis}</div></div>

<h2>1. Hoeveel levert elk kanaal op?</h2>
<p><b>ROAS</b> (return on ad spend: opbrengst per euro die je uitgeeft) is de kern. Hieronder staat per kanaal de best passende waarde (de stip) en het <b>90%-interval</b>: de bandbreedte waarvan we 90% zeker zijn dat de echte waarde erin ligt. Een smalle balk betekent dat je erop kunt sturen, een brede balk dat de data het kanaal niet scherp kan bepalen.{bekend_zin}</p>
<div class="card">{roas_grafiek()}</div>
<div class="card"><table>
<tr><th>Kanaal</th><th>Besteding</th><th>Aandeel in uitkomst</th><th>ROAS<br><small>(90%-interval)</small></th><th>Hoe zeker?</th><th>Marginale ROAS</th>{kop_bekend}</tr>
{kanaal_rijen}</table>
<p><small><b>Marginale ROAS</b> is wat een extra euro bovenop de huidige besteding oplevert. Die ligt lager dan de gemiddelde ROAS doordat elk kanaal verzadigt: de eerste euro's werken beter dan de laatste.</small></p></div>

<h2>2. Past het model bij de werkelijkheid?</h2>
<p>De blauwe lijn is wat het model verwacht, de zwarte lijn wat er echt is gebeurd. Het lichtblauwe vlak is het 90%-interval.</p>
<div class="card">{lijngrafiek()}{legenda([('#1b1b18','werkelijk'),('#2a6fdb','model')])}</div>

<h2>3. Waar komt de uitkomst vandaan?</h2>
<p>De opbouw per periode. Grijs is de <b>basis</b> (wat je ook zonder deze media zou halen: bestaande klanten, merkbekendheid, seizoen). Het model rekent {nl(bl['mean']*100,0)}% tot de basis (90% zeker tussen {nl(bl['p05']*100,0)}% en {nl(bl['p95']*100,0)}%).</p>
<div class="card">{stapelgrafiek()}{legenda([(COL['baseline'],'basis')] + [(COL[c], LAB[c]) for c in CH])}</div>

{curves_blok}

<h2>5. Hoe betrouwbaar is het model?</h2>
<p><b>Oordeel: {'rekenwerk in orde' if reken_ok else 'rekenwerk niet betrouwbaar'}.</b></p>
<h3>Het rekenwerk</h3>
<div class="card"><table>
<tr><th>Controle</th><th>In gewone taal</th><th>Uitkomst</th><th>Norm</th></tr>
<tr><td>R-hat</td><td>Komen de {dg['n_chains']} losse rekenrondes op hetzelfde uit?</td>{vink(rhat_ok)}{nl(dg['max_rhat'],3)}</td><td>≤ 1,01</td></tr>
<tr><td>Divergenties</td><td>Vloog het rekenwerk ergens uit de bocht?</td>{vink(div_ok)}{dg['divergences']}</td><td>0</td></tr>
<tr><td>ESS (effectieve steekproefgrootte)</td><td>Hoeveel onafhankelijke trekkingen zijn bruikbaar om de bandbreedtes te bepalen?</td>{vink(ess_ok)}minimaal {nl(dg['min_ess'],0)}</td><td>≥ 400</td></tr>
</table></div>
{cv_blok}

<h2>6. Waar moet je voorzichtig mee zijn?</h2>
<ul>{lijst_punten}</ul>

{budget_blok}

{test_blok}

<h2>9. Wat is de volgende stap?</h2>
<ol>{volgende}</ol>

<footer>Gemaakt met pymc-marketing {d['provenance']['environment']['pymc_marketing']} · run <code>{RUN}</code> · {nl(dg['n_draws'],0)} trekkingen × {dg['n_chains']} rekenrondes · gegevens: <code>{d['provenance'].get('data_path','')}</code><br>
Uitleg van alle termen: <code>docs/begrippen.md</code>. Technische details: <code>diagnostics_report.md</code>{' en <code>cv_report.md</code>' if cv else ''}.</footer>
</main></body></html>"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(OUT, len(html), "| oordeel:", OORDEEL[1], "| aandachtspunten:", len(punten))
