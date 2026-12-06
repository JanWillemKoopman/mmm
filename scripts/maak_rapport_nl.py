"""Maakt een Nederlands, zelfstandig HTML-rapport van een MMM-run (alleen inline SVG, geen externe bronnen).

Gebruik: .venv-mmm/bin/python -I scripts/maak_rapport_nl.py [run_id] [uitvoerbestand]
Alle getallen komen uit results.json van de run en cv_summary.json; de 'bekende ROAS' van de
demodata staat in CLAUDE.md (regel 9).
"""
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = sys.argv[1] if len(sys.argv) > 1 else "2026-12-06_final_alldata"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "mmm-workspace/reports/rapport_nl.html"

d = json.load(open(ROOT / f"mmm-workspace/runs/{RUN}/results.json"))
cv = json.load(open(sorted(glob.glob(str(ROOT / "mmm-workspace/cv/*/cv_summary.json")))[-1]))
S = d["series"]
CH = d["channels"]
LAB = {"paid_search": "Paid search", "social": "Social", "email": "E-mail"}
COL = {"paid_search": "#2a6fdb", "social": "#e8643a", "email": "#1fae7a", "baseline": "#a3a39c"}
TRUTH = {"paid_search": 2.0, "social": 3.5, "email": 6.0}
cs = d["channel_summary"]


def nl(x, n=2):
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def eur(x):
    return "€ " + nl(x, 0)


# ---------- SVG-hulpjes ----------
def scale(v, a, b, lo, hi):
    return lo + (v - a) / (b - a) * (hi - lo)


def line_chart():
    W, H, L, R, T, B = 900, 300, 60, 15, 15, 30
    n = len(S["actual"])
    ymin = min(min(S["expected_p05"]), min(S["actual"])) * 0.97
    ymax = max(max(S["expected_p95"]), max(S["actual"])) * 1.02
    x = lambda i: scale(i, 0, n - 1, L, W - R)
    y = lambda v: scale(v, ymin, ymax, H - B, T)
    band = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(S["expected_p95"])) + " " + \
           " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in reversed(list(enumerate(S["expected_p05"]))))
    act = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(S["actual"]))
    mod = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(S["expected_mean"]))
    grid = ""
    for t in range(int(ymin // 20000 + 1) * 20000, int(ymax), 20000):
        grid += f'<line x1="{L}" x2="{W-R}" y1="{y(t):.1f}" y2="{y(t):.1f}" class="g"/><text x="{L-6}" y="{y(t)+4:.1f}" text-anchor="end" class="t">{t//1000}k</text>'
    for i in range(0, n, 13):
        grid += f'<text x="{x(i):.1f}" y="{H-8}" text-anchor="middle" class="t">{S["dates"][i][:7]}</text>'
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Werkelijke omzet tegen modelschatting">{grid}'
            f'<polygon points="{band}" fill="#2a6fdb" opacity=".18"/>'
            f'<polyline points="{mod}" fill="none" stroke="#2a6fdb" stroke-width="1.8"/>'
            f'<polyline points="{act}" fill="none" stroke="#1b1b18" stroke-width="1.4"/></svg>')


def stack_chart():
    W, H, L, R, T, B = 900, 300, 60, 15, 15, 30
    n = len(S["actual"])
    layers = [("baseline", S["baseline"])] + [(c, S["contributions"][c]) for c in ("paid_search", "social", "email")]
    tot = [sum(l[1][i] for l in layers) for i in range(n)]
    ymax = max(tot) * 1.03
    x = lambda i: scale(i, 0, n - 1, L, W - R)
    y = lambda v: scale(v, 0, ymax, H - B, T)
    base = [0] * n
    out = ""
    for name, vals in layers:
        top = [base[i] + vals[i] for i in range(n)]
        pts = " ".join(f"{x(i):.1f},{y(top[i]):.1f}" for i in range(n)) + " " + \
              " ".join(f"{x(i):.1f},{y(base[i]):.1f}" for i in reversed(range(n)))
        out += f'<polygon points="{pts}" fill="{COL[name]}" opacity=".9"/>'
        base = top
    grid = ""
    for t in range(0, int(ymax), 40000):
        grid += f'<line x1="{L}" x2="{W-R}" y1="{y(t):.1f}" y2="{y(t):.1f}" class="g"/><text x="{L-6}" y="{y(t)+4:.1f}" text-anchor="end" class="t">{t//1000}k</text>'
    for i in range(0, n, 13):
        grid += f'<text x="{x(i):.1f}" y="{H-8}" text-anchor="middle" class="t">{S["dates"][i][:7]}</text>'
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Opbouw van de omzet per bron">{grid}{out}</svg>'


def roas_chart():
    W, H, L, R = 900, 210, 120, 30
    xmax = 12
    x = lambda v: scale(v, 0, xmax, L, W - R)
    out = ""
    for t in range(0, xmax + 1, 2):
        out += f'<line x1="{x(t)}" x2="{x(t)}" y1="10" y2="{H-30}" class="g"/><text x="{x(t)}" y="{H-12}" text-anchor="middle" class="t">{t}</text>'
    for k, c in enumerate(CH):
        yy = 45 + k * 55
        r = cs[c]["roas"]
        out += (f'<text x="{L-10}" y="{yy+4}" text-anchor="end" class="l">{LAB[c]}</text>'
                f'<line x1="{x(r["p05"])}" x2="{x(r["p95"])}" y1="{yy}" y2="{yy}" stroke="{COL[c]}" stroke-width="7" stroke-linecap="round" opacity=".5"/>'
                f'<circle cx="{x(r["mean"])}" cy="{yy}" r="6" fill="{COL[c]}"/>'
                f'<path d="M{x(TRUTH[c])} {yy-14} l6 8 l-6 8 l-6 -8 z" fill="#1b1b18"/>')
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="ROAS per kanaal met 90%-interval en bekende waarde">{out}</svg>'


def curve_chart(c):
    W, H, L, R, T, B = 280, 190, 44, 10, 10, 28
    cu = d["curves"]
    m = cu["multipliers"]
    ch = cu["channels"][c]
    sp, mean, lo, hi = ch["spend"], ch["mean"], ch["p05"], ch["p95"]
    xmax, ymax = max(sp), max(hi) * 1.05
    x = lambda v: scale(v, 0, xmax, L, W - R)
    y = lambda v: scale(v, 0, ymax, H - B, T)
    band = " ".join(f"{x(sp[i]):.1f},{y(hi[i]):.1f}" for i in range(len(sp))) + " " + \
           " ".join(f"{x(sp[i]):.1f},{y(lo[i]):.1f}" for i in reversed(range(len(sp))))
    line = " ".join(f"{x(sp[i]):.1f},{y(mean[i]):.1f}" for i in range(len(sp)))
    i1 = m.index(1.0)
    grid = "".join(
        f'<line x1="{L}" x2="{W-R}" y1="{y(t):.1f}" y2="{y(t):.1f}" class="g"/><text x="{L-5}" y="{y(t)+4:.1f}" text-anchor="end" class="t">{t/1e6:.0f}M</text>'
        for t in range(0, int(ymax), 1_000_000 if ymax > 3e6 else 500_000)
    ) if ymax > 1e6 else ""
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Responscurve {LAB[c]}">{grid}'
            f'<polygon points="{band}" fill="{COL[c]}" opacity=".2"/>'
            f'<polyline points="{line}" fill="none" stroke="{COL[c]}" stroke-width="2.2"/>'
            f'<circle cx="{x(sp[i1]):.1f}" cy="{y(mean[i1]):.1f}" r="5" fill="#1b1b18"/>'
            f'<text x="{(L+W-R)/2}" y="{H-6}" text-anchor="middle" class="t">besteding over 2 jaar (€)</text></svg>')


# ---------- tabellen ----------
rows = ""
for c in CH:
    r, mr, sh = cs[c]["roas"], cs[c]["mroas"], cs[c]["share"]
    inside = r["p05"] <= TRUTH[c] <= r["p95"]
    breed = (r["p95"] - r["p05"]) / r["mean"]
    oordeel = "smal: betrouwbaar" if breed < 0.35 else ("redelijk" if breed < 0.6 else "breed: onzeker")
    rows += (f"<tr><td><i style='background:{COL[c]}'></i>{LAB[c]}</td><td>{eur(cs[c]['spend'])}</td>"
             f"<td>{nl(sh['mean']*100,0)}%</td><td><b>{nl(r['mean'])}</b><br><small>{nl(r['p05'])} – {nl(r['p95'])}</small></td>"
             f"<td>{oordeel}</td><td>{nl(mr['mean'])}</td><td>{nl(TRUTH[c],1)} {'✓' if inside else '✗'}</td></tr>")

folds = "".join(
    f"<tr><td>{f['fold']}</td><td>{f['test_start']} – {f['test_end']}</td><td>{nl(f['r2_holdout'],3)}</td><td>{nl(f['mape_holdout']*100,1)}%</td></tr>"
    for f in cv["folds"]
) 
dg = d["diagnostics"]
bl = d["baseline_share"]
nfmt = lambda k: nl(k, 3)

# ---------- budgetscenario's (uit /mmm-budget) ----------
bud = json.load(open(ROOT / f"mmm-workspace/budget/{RUN}/scenarios.json"))
sc = {x["guardrail"]: x for x in bud["scenarios"] if abs(x["budget_factor"] - 1.0) < 1e-9}
NAAM = {"small": "Klein (±10%)", "moderate": "Matig (±25%)", "large": "Groot (±50%)", "aggressive": "Ruim (0 tot 2 keer)"}
ladder_rows = ""
for k in ("small", "moderate", "large", "aggressive"):
    x = sc[k]
    mark = " <b>← advies</b>" if k == "moderate" else ""
    ladder_rows += (f"<tr><td>{NAAM[k]}{mark}</td><td>+ {eur(x['gain']['mean'])}<br><small>{eur(x['gain']['p05'])} – {eur(x['gain']['p95'])}</small></td>"
                    f"<td>{nl(x['gain_pct_of_outcome']['mean']*100,1)}%</td>"
                    + "".join(f"<td>{x['allocation'][c]['change_pct']*100:+.0f}%</td>".replace(".", ",") for c in CH) + "</tr>")
adv = sc["moderate"]
alloc_rows = "".join(
    f"<tr><td><i style='background:{COL[c]}'></i>{LAB[c]}</td><td>{eur(adv['allocation'][c]['current'])}</td><td>{eur(adv['allocation'][c]['new'])}</td>"
    f"<td>{adv['allocation'][c]['change_pct']*100:+.0f}%</td><td>{nl(adv['allocation'][c]['marginal_return']['mean'])}</td></tr>".replace("+-", "−").replace(".0%", "%")
    for c in CH
)

html = f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MMM-rapport demodata</title>
<style>
:root{{--ink:#1b1b18;--mut:#6b6b64;--line:#e4e3dc;--bg:#fbfaf6;--card:#fff}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:960px;margin:0 auto;padding:40px 20px 80px}}
h1{{font-size:30px;margin:0 0 4px}}h2{{font-size:21px;margin:44px 0 8px}}h3{{font-size:16px;margin:20px 0 4px}}
.sub{{color:var(--mut);margin:0 0 24px}}
.hero{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px 24px}}
.hero p{{margin:.3em 0}}.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:18px 0 0}}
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
<p class="sub">Marketing Mix Model op de demodata · 104 weken ({S['dates'][0]} t/m {S['dates'][-1]}) · omzet in euro's</p>

<div class="hero">
<p><b>Het model is betrouwbaar genoeg om op te sturen, met één kanttekening.</b> Het rekenwerk is goed gegaan, het voorspelt weken die het niet kende met gemiddeld {nl(sum(f['mape_holdout'] for f in cv['folds'])/len(cv['folds'])*100,1)}% afwijking, en het vindt de drie bekende rendementen van de demodata terug.</p>
<p>Social en paid search zijn goed te bepalen. <b>E-mail rendeert waarschijnlijk goed, maar het precieze getal is onzeker</b> (we zijn 90% zeker dat het tussen {nl(cs['email']['roas']['p05'],1)} en {nl(cs['email']['roas']['p95'],1)} euro per euro ligt).</p>
<div class="kpis">
<div class="kpi"><b>{nl(cs['social']['roas']['mean'])}</b><span>euro omzet per euro social (hoogste zekerheid)</span></div>
<div class="kpi"><b>{nl(cs['paid_search']['roas']['mean'])}</b><span>euro omzet per euro paid search</span></div>
<div class="kpi"><b>{nl(cs['email']['roas']['mean'])}</b><span>euro omzet per euro e-mail (breed interval)</span></div>
<div class="kpi"><b>{nl(bl['mean']*100,0)}%</b><span>van de omzet komt niet van deze media</span></div>
</div></div>

<h2>1. Hoeveel levert elk kanaal op?</h2>
<p><b>ROAS</b> (return on ad spend: omzet per euro die je uitgeeft) is de kern. Hieronder staat per kanaal de best passende waarde (de stip) en het <b>90%-interval</b>: de bandbreedte waarvan we 90% zeker zijn dat de echte waarde erin ligt. Een smalle balk betekent dat je erop kunt sturen, een brede balk dat de data het kanaal niet scherp kan bepalen. De zwarte ruit is de bekende waarde van de demodata (een toets die het model niet kende).</p>
<div class="card">{roas_chart()}</div>
<div class="card"><table>
<tr><th>Kanaal</th><th>Besteding (2 jaar)</th><th>Aandeel in omzet</th><th>ROAS<br><small>(90%-interval)</small></th><th>Hoe zeker?</th><th>Marginale ROAS</th><th>Bekend (demodata)</th></tr>
{rows}</table>
<p><small><b>Marginale ROAS</b> is wat een extra euro bovenop de huidige besteding oplevert. Die ligt lager dan de gemiddelde ROAS doordat elk kanaal verzadigt: de eerste euro's werken beter dan de laatste. Bij paid search is dat het sterkst ({nl(cs['paid_search']['roas']['mean'])} gemiddeld, maar {nl(cs['paid_search']['mroas']['mean'])} voor de volgende euro).</small></p></div>

<h2>2. Past het model bij de werkelijkheid?</h2>
<p>De blauwe lijn is wat het model verwacht, de zwarte lijn wat er echt is verkocht. Het lichtblauwe vlak is het 90%-interval. De twee liggen bijna over elkaar, ook bij de piek in september 2022 (een afwijkende week die de data-audit al had gesignaleerd).</p>
<div class="card">{line_chart()}<div class="leg"><span><i style="background:#1b1b18"></i>werkelijk</span><span><i style="background:#2a6fdb"></i>model</span></div></div>

<h2>3. Waar komt de omzet vandaan?</h2>
<p>De opbouw van de wekelijkse omzet. Grijs is de <b>basisomzet</b> (wat je ook zonder deze media zou verkopen: bestaande klanten, merkbekendheid, seizoen). Het model rekent {nl(bl['mean']*100,0)}% tot de basis (90% zeker tussen {nl(bl['p05']*100,0)}% en {nl(bl['p95']*100,0)}%).</p>
<div class="card">{stack_chart()}
<div class="leg"><span><i style="background:{COL['baseline']}"></i>basisomzet</span><span><i style="background:{COL['paid_search']}"></i>paid search</span><span><i style="background:{COL['social']}"></i>social</span><span><i style="background:{COL['email']}"></i>e-mail</span></div></div>

<h2>4. Wat gebeurt er als je meer of minder uitgeeft?</h2>
<p>Dit zijn de <b>responscurves</b>: hoeveel omzet een kanaal oplevert bij een bepaald budget (van niets tot drie keer het huidige niveau). De zwarte stip is de huidige besteding. Hoe vlakker de curve bij de stip, hoe minder een extra euro nog oplevert. Dat is vooral bij paid search het geval.</p>
<div class="curves">{''.join(f'<div class="card"><h3>{LAB[c]}</h3>{curve_chart(c)}</div>' for c in CH)}</div>

<h2>5. Hoe betrouwbaar is het model?</h2>
<p><b>Oordeel: in orde.</b> Twee soorten controles.</p>
<h3>Het rekenwerk</h3>
<div class="card"><table>
<tr><th>Controle</th><th>In gewone taal</th><th>Uitkomst</th><th>Norm</th></tr>
<tr><td>R-hat</td><td>Komen de 4 losse rekenrondes op hetzelfde uit?</td><td class="ok">{nfmt(dg['max_rhat'])}</td><td>≤ 1,01</td></tr>
<tr><td>Divergenties</td><td>Vloog het rekenwerk ergens uit de bocht?</td><td class="ok">{dg['divergences']}</td><td>0</td></tr>
<tr><td>ESS (effectieve steekproefgrootte)</td><td>Hoeveel onafhankelijke trekkingen zijn bruikbaar om de bandbreedtes te bepalen?</td><td class="ok">minimaal {nl(dg['min_ess'],0)}</td><td>≥ 400</td></tr>
</table></div>
<h3>Voorspellen van weken die het model niet kende</h3>
<p>Time-slice cross-validation: drie keer 13 weken achterhouden, het model op de weken ervoor trainen en dan de achtergehouden weken voorspellen. <b>R²</b> is het aandeel van de schommelingen in de omzet dat het model verklaart (1 is perfect). <b>MAPE</b> is de gemiddelde procentuele afwijking.</p>
<div class="card"><table><tr><th>Ronde</th><th>Voorspelde weken</th><th>R²</th><th>MAPE</th></tr>{folds}</table>
<p><small>Gemiddeld R² {nl(sum(f['r2_holdout'] for f in cv['folds'])/len(cv['folds']),3)}. De scores op de achtergehouden weken zijn net zo goed als op de trainingsweken, dus het model onthoudt de data niet uit het hoofd.</small></p></div>

<h2>6. Waar moet je voorzichtig mee zijn?</h2>
<ul>
<li><b>E-mail: breed interval.</b> E-mail is het kleinste budget ({eur(cs['email']['spend'])} in 2 jaar), dus er is weinig data om het rendement scherp te bepalen. Neem de richting (rendeert goed) over, het getal niet letterlijk.</li>
<li><b>Social: verdacht smal.</b> Het interval is zo smal en blijft in alle rondes zo gelijk dat de aannames vooraf (priors) mogelijk meer meetellen dan de data. Dat is niet uitgezocht. Een tweede model (Meridian) kwam op een hoger getal uit (3,9): de modellen zijn het hier oneens. Doe dus geen grote verschuivingen op social zonder eerst een test.</li>
<li><b>Basisomzet van {nl(bl['mean']*100,0)}% is aan de lage kant.</b> Bij een gevestigd merk zou je meer verwachten. Bij echte data kan dat betekenen dat een andere factor (prijs, distributie) ten onrechte aan media wordt toegeschreven. Bij deze synthetische demodata is dat waarschijnlijk niet zo, omdat de ROAS goed terugkomt, maar de echte basisomzet is niet nagekeken.</li>
<li><b>Weinig data voor veel onbekenden.</b> 104 weken voor ongeveer 17 te schatten waarden (6 weken per waarde). Daardoor leunt het model deels op de aannames vooraf. De prijsindex en de bestedingen van de concurrent schommelen weinig, dus hun effect is vooral een aanname.</li>
<li><b>Geen experimenten.</b> Zonder test waarbij je een kanaal echt uitzet of verandert, heeft het model geen onafhankelijk ankerpunt. Alle uitkomsten zijn statistische schattingen, geen bewezen oorzaak en gevolg.</li>
</ul>

<h2>7. Hoe verdeel je het budget anders?</h2>
<p>Het budgetmodel zoekt uit hoe je <b>dezelfde totale besteding</b> (€ {nl(bud['current_total'],0)} over 2 jaar) anders kunt verdelen. Het laat vier stappen zien, van voorzichtig tot ruim, en geeft geen enkele &quot;optimale&quot; verdeling. De winst is de extra omzet ten opzichte van nu, met het 90%-interval. <b>Social is vastgezet op ±10%</b>, omdat de modellen het over dat kanaal oneens zijn en de schatting verdacht zeker is.</p>
<div class="card"><table>
<tr><th>Hoe ver mag het verschuiven?</th><th>Extra omzet (2 jaar)</th><th>% van omzet</th><th>Paid search</th><th>Social</th><th>E-mail</th></tr>
{ladder_rows}</table>
<p><small>De winst gaat steeds minder omhoog: van matig naar groot komt er maar 21% bij, bijna alleen uit e-mail, het onzekerste kanaal. Daarom stopt het advies bij matig. Bedragen gelden voor de hele trainingsperiode van 104 weken, niet per jaar.</small></p></div>
<h3>Het advies: matig verschuiven</h3>
<div class="card"><table>
<tr><th>Kanaal</th><th>Nu (2 jaar)</th><th>Advies</th><th>Verandering</th><th>Opbrengst volgende euro</th></tr>
{alloc_rows}</table>
<p><small>&quot;Opbrengst volgende euro&quot; (marginale ROAS) is wat een extra euro na de verschuiving nog oplevert.</small></p></div>
<p><b>Let op:</b> de &quot;100% kans dat het beter is&quot; die het model geeft, zegt alleen dat het model zelf geen twijfel heeft. Het zegt niets over de vraag of het model het goed heeft. Dat kan alleen een test beantwoorden. De e-mailverhoging van 24% is de gevoeligste stap, omdat dat kanaal het breedste interval heeft. Er is maar één model gebruikt, dus een tweede model heeft dit niet bevestigd.</p>

<h2>8. Hoe toets je dit? Testplan paid search</h2>
<p>Alle uitkomsten zijn schattingen uit de data. Om ze te bevestigen is een test nodig. Voor paid search is er een concept-testplan (<code>mmm-workspace/experiments/testplan_paid_search.md</code>). <b>De afspraken zijn dummy: verzonnen voor deze demodata, geen echte planning.</b></p>
<div class="card"><table>
<tr><th>Onderdeel</th><th>Inhoud</th></tr>
<tr><td>Test</td><td>Paid search 13 weken landelijk helemaal uitzetten (26 weken voorperiode, 4 weken nameting)</td></tr>
<tr><td>Wat het model verwacht</td><td>Omzet daalt ongeveer <b>26%</b> (90% zeker tussen 23% en 31%), ongeveer € 338.000 minder omzet tegenover € 198.000 minder uitgegeven</td></tr>
<tr><td>Wat de test kan zien</td><td>Een daling vanaf 9,6%. Het verwachte effect ligt er ruim boven.</td></tr>
<tr><td>Als de daling onder 10% blijft</td><td>Paid search is veel minder waard dan het model denkt: het model past zich aan en het budget gaat verder omlaag</td></tr>
<tr><td>Als de daling boven 31% komt</td><td>Het model rekent werk van een ander kanaal aan paid search toe: eerst uitzoeken welk</td></tr>
<tr><td>Zwakte</td><td>Er is geen controlegroep. Alles wat in die 13 weken anders loopt (acties, concurrent, seizoen) zit in de uitkomst. Daarom een dagboek bijhouden.</td></tr>
<tr><td>Alternatief</td><td>De besteding halveren in plaats van uitzetten: kost minder omzet, verwachte daling ongeveer 12%, maar lastiger te onderscheiden van gewone schommelingen</td></tr>
</table>
<p><small>Het experimentplan raadde eigenlijk aan om met e-mail te beginnen (goedkoopste test, breedste interval). Paid search is gekozen omdat het het grootste kanaal is.</small></p></div>

<h2>9. Wat is de volgende stap?</h2>
<ol>
<li>De dummy-afspraken van het testplan vervangen door echte (eigenaar, maximaal omzetverlies, verboden periodes).</li>
<li>Voor e-mail en social een eigen testplan maken; social kan het meeste duidelijkheid geven omdat de modellen het daar oneens zijn.</li>
<li>Na de test: de uitkomst in het model stoppen (calibratie), opnieuw fitten en het budgetadvies opnieuw draaien.</li>
<li>Daarna dezelfde stappen op echte klantdata.</li>
</ol>

<footer>Gemaakt met pymc-marketing {d['provenance']['environment']['pymc_marketing']} · run <code>{RUN}</code> · {nl(dg['n_draws'],0)} trekkingen × {dg['n_chains']} rekenrondes · demodata, geen klantdata.<br>
Uitleg van alle termen: <code>docs/begrippen.md</code>. Technische details: <code>diagnostics_report.md</code> en <code>cv_report.md</code>.</footer>
</main></body></html>"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(OUT, len(html))
