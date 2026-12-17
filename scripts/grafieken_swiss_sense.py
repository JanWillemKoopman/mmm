"""Grafieken voor het Swiss Sense-rapport, uit docs/swiss-sense/rapport/analyse.json.

Huisstijl: Raleway, antraciet #1C2125 als tekstinkt, Swiss Sense-rood #E30414 voor online
activiteiten, antraciet voor offline media. Winkelomzet blauw #2F6FA0 en online omzet oker
#B8862E (palet gecontroleerd met de dataviz-validator: geen kleurenblind-conflict in de
combinaties die samen in één grafiek staan). Statische PNG's voor HTML en PDF.

Gebruik: .venv-mmm/bin/python scripts/grafieken_swiss_sense.py
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAP = ROOT / "docs" / "swiss-sense" / "rapport"
FIG = RAP / "figuren"
FIG.mkdir(parents=True, exist_ok=True)
for f in glob.glob(str(RAP / "fonts" / "*.ttf")):
    fm.fontManager.addfont(f)

INK, MUTED, GRID = "#1C2125", "#5F6468", "#E4E0DA"
RED, OFF = "#E30414", "#1C2125"
WINKEL, ONLINE = "#2F6FA0", "#B8862E"
BASIS = "#D8D1C7"
BAND_ALPHA = 0.18

plt.rcParams.update({
    "font.family": "Raleway", "font.size": 9, "text.color": INK, "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID, "axes.linewidth": 0.8, "xtick.color": MUTED, "ytick.color": MUTED,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "legend.fontsize": 8, "figure.dpi": 100, "savefig.dpi": 220,
    "axes.titlesize": 10, "axes.titleweight": 700, "axes.titlelocation": "left", "axes.titlepad": 8,
})

A = json.loads((RAP / "analyse.json").read_text())
L = A["labels"]
K = A["kanaal"]
PAID = [c for c in A["kanalen"] if c != "email_sends"]


def eur(x, _=None, d=0):
    a = abs(x)
    if a >= 1e6:
        s = f"€ {x / 1e6:,.{max(d, 1)}f} mln"
    elif a >= 1e3:
        s = f"€ {x / 1e3:,.0f}k"
    else:
        s = f"€ {x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def num(x, d=2):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def kleur(c):
    return OFF if c in A["offline"] else RED


def save(fig, naam):
    fig.savefig(FIG / f"{naam}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def datum(xs):
    return pd.to_datetime(xs)


def fmt_tijd(ax):
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


# 1. omzet per jaar, winkel en online --------------------------------------------------
def omzet_per_jaar():
    d = pd.DataFrame(A["omzet"]["per_jaar"])
    d = d[d.j >= 2023]
    fig, ax = plt.subplots(figsize=(6.6, 2.8))
    x = np.arange(len(d))
    ax.bar(x, d.omzet_winkel / 1e6, color=WINKEL, width=0.55, label="Winkel")
    ax.bar(x, d.omzet_online / 1e6, bottom=d.omzet_winkel / 1e6, color=ONLINE, width=0.55,
           label="Online", edgecolor="white", linewidth=1.5)
    for i, r in enumerate(d.itertuples()):
        tot = (r.omzet_winkel + r.omzet_online) / 1e6
        ax.text(i, tot + 3, f"€ {num(tot, 0)} mln", ha="center", fontsize=8, fontweight=700)
        ax.text(i, r.omzet_winkel / 2e6, f"{r.omzet_winkel / (r.omzet_winkel + r.omzet_online):.0%}".replace(".", ","),
                ha="center", color="white", fontsize=8, fontweight=700)
    ax.set_xticks(x, d.j.astype(str))
    ax.set_ylabel("omzet (€ mln)")
    ax.set_ylim(0, d[["omzet_winkel", "omzet_online"]].sum(axis=1).max() / 1e6 * 1.15)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.12))
    save(fig, "f01_omzet_per_jaar")


# 2. mediamix: besteding per kanaal per jaar -------------------------------------------
def mediamix():
    rows = sorted(PAID + ["search_brand", "affiliate"], key=lambda c: -np.mean(
        [r[c] for r in A["omzet"]["besteding_per_jaar_kanaal"] if r["j"] >= 2023]))
    vals = [np.mean([r[c] for r in A["omzet"]["besteding_per_jaar_kanaal"] if r["j"] >= 2023]) for c in rows]
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    y = np.arange(len(rows))[::-1]
    for yi, c, v in zip(y, rows, vals):
        uit = c in ("search_brand", "affiliate")
        ax.barh(yi, v / 1e6, color=kleur(c), height=0.62, alpha=0.35 if uit else 1)
        ax.text(v / 1e6 + 0.06, yi, eur(v) + ("  (niet als oorzaak in model)" if uit else ""),
                va="center", fontsize=7.5, color=MUTED if uit else INK)
    ax.set_yticks(y, [L[c] for c in rows])
    ax.set_xlabel("gemiddelde besteding per jaar (€ mln)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(vals) / 1e6 * 1.35)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=RED, label="online activiteiten"), Patch(color=OFF, label="offline media")],
              loc="lower right")
    save(fig, "f02_mediamix")


# 3. besteding door de tijd, kleine veelvouden ------------------------------------------
def besteding_tijd():
    w = A["weekreeks"]
    cs = PAID + ["search_brand", "affiliate"]
    cs = sorted(cs, key=lambda c: (c not in A["offline"], c))
    fig, axs = plt.subplots(5, 3, figsize=(6.8, 7.6), sharex=True)
    d = datum(w["datum"])
    for ax, c in zip(axs.flat, cs):
        ax.fill_between(d, np.array(w[c]) / 1e3, color=kleur(c), linewidth=0, alpha=0.9)
        ax.set_title(L[c], fontsize=8, pad=3)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}k"))
        ax.tick_params(labelsize=7)
        fmt_tijd(ax)
    for ax in axs.flat[len(cs):]:
        ax.axis("off")
    fig.text(0.0, 1.0, "Besteding per week (€ duizend)", fontsize=8, color=MUTED)
    fig.tight_layout(h_pad=0.8)
    save(fig, "f03_besteding_tijd")


# 4. fit ---------------------------------------------------------------------------------
def fit(naam, kleur_):
    f = A["fit"][naam]["reeks"]
    d = datum(f["datum"])
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    ax.fill_between(d, np.array(f["p05"]) / 1e6, np.array(f["p95"]) / 1e6, color=kleur_, alpha=BAND_ALPHA,
                    linewidth=0, label="90%-band van het model")
    ax.plot(d, np.array(f["model"]) / 1e6, color=kleur_, lw=1.6, label="model")
    ax.plot(d, np.array(f["werkelijk"]) / 1e6, color=INK, lw=0.9, ls=(0, (2, 1.5)), label="werkelijk")
    ax.set_ylabel("omzet per week (€ mln)")
    fmt_tijd(ax)
    ax.legend(ncol=3, loc="upper left", bbox_to_anchor=(0, 1.15))
    save(fig, f"f04_fit_{naam}")


# 5. decompositie ------------------------------------------------------------------------
def decompositie(naam):
    dd = A["decompositie"][naam]
    d = datum(dd["datum"])
    b, off, on = (np.array(dd[k]) / 1e6 for k in ("basis", "offline", "online"))
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.stackplot(d, b, off, on, colors=[BASIS, OFF, RED], linewidth=0,
                 labels=["basis (zonder media)", "offline media", "online activiteiten"])
    ax.plot(d, np.array(dd["werkelijk"]) / 1e6, color=INK, lw=0.7, ls=(0, (2, 1.5)), label="werkelijk")
    ax.set_ylabel("omzet per week (€ mln)")
    fmt_tijd(ax)
    ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, 1.16))
    save(fig, f"f05_decompositie_{naam}")


# 6. bijdrage per kanaal: winkel + online -----------------------------------------------
def bijdrage():
    cs = sorted(A["kanalen"], key=lambda c: K[c]["bijdrage_totaal_per_jaar"]["gem"])
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    for yi, c in enumerate(cs):
        w = K[c]["bijdrage_winkel_per_jaar"]["gem"] / 1e6
        o = K[c]["bijdrage_online_per_jaar"]["gem"] / 1e6
        t = K[c]["bijdrage_totaal_per_jaar"]
        ax.barh(yi, w, color=WINKEL, height=0.62, label="winkelomzet" if yi == 0 else None)
        ax.barh(yi, o, left=w, color=ONLINE, height=0.62, edgecolor="white", linewidth=1.2,
                label="online omzet" if yi == 0 else None)
        ax.plot([t["p05"] / 1e6, t["p95"] / 1e6], [yi + 0.42] * 2, color=MUTED, lw=1)
        ax.text(t["p95"] / 1e6 + 0.2, yi, eur(t["gem"]), va="center", fontsize=7.5)
    ax.set_yticks(range(len(cs)), [L[c] for c in cs])
    ax.set_xlabel("extra omzet per jaar door het kanaal (€ mln); lijntje = 90%-interval totaal")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right")
    save(fig, "f06_bijdrage_kanaal")


# 7. ROAS met interval -------------------------------------------------------------------
def roas():
    cs = sorted(PAID, key=lambda c: K[c]["roas_totaal"]["med"])
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 4.0), sharey=True)
    for ax, key, titel in ((axs[0], "roas_winkel", "Alleen winkelomzet"), (axs[1], "roas_totaal", "Winkel + online")):
        for yi, c in enumerate(cs):
            r = K[c][key]
            ax.plot([r["p05"], r["p95"]], [yi, yi], color=kleur(c), lw=2.2, solid_capstyle="round", alpha=0.45)
            ax.plot(r["med"], yi, "o", color=kleur(c), ms=6, mec="white", mew=1.2)
            ax.text(r["p95"] + 0.15, yi, num(r["med"], 1), va="center", fontsize=7.5)
        ax.axvline(1, color=INK, lw=0.8, ls=":")
        ax.set_title(titel, fontsize=9)
        ax.set_xlim(0, max(K[c][key]["p95"] for c in cs) * 1.18)
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(range(len(cs)), [L[c] for c in cs])
    fig.text(0.5, -0.02, "omzet per uitgegeven euro (punt = middenschatting, balk = 90%-interval; stippellijn = € 1 terug)",
             ha="center", fontsize=8, color=MUTED)
    fig.tight_layout()
    save(fig, "f07_roas")


# 8. deel van het effect dat in de winkel landt -------------------------------------------
def aandeel_winkel():
    cs = sorted(A["kanalen"], key=lambda c: K[c]["aandeel_winkel"]["med"])
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    for yi, c in enumerate(cs):
        r = K[c]["aandeel_winkel"]
        ax.barh(yi, r["med"] * 100, color=WINKEL, height=0.6)
        ax.barh(yi, 100 - r["med"] * 100, left=r["med"] * 100, color=ONLINE, height=0.6,
                edgecolor="white", linewidth=1.2)
        ax.plot([r["p05"] * 100, r["p95"] * 100], [yi] * 2, color="white", lw=1.2)
        ax.text(2, yi, f"{r['med']:.0%}".replace(".", ","), va="center", color="white", fontsize=7.5, fontweight=700)
    ax.set_yticks(range(len(cs)), [L[c] for c in cs])
    ax.set_xlim(0, 100)
    ax.set_xlabel("deel van het effect in de winkel (blauw) en online (oker), in %; witte lijn = 90%-interval")
    ax.grid(axis="y", visible=False)
    save(fig, "f08_aandeel_winkel")


# 9. responscurves -----------------------------------------------------------------------
def curves():
    cs = sorted(PAID, key=lambda c: (c not in A["offline"], c))
    n = len(cs)
    rows = int(np.ceil(n / 3))
    fig, axs = plt.subplots(rows, 3, figsize=(6.8, 2.0 * rows))
    for ax, c in zip(axs.flat, cs):
        cv = A["curves"][c]
        x = np.array(cv["week_besteding"]) / 1e3
        ax.fill_between(x, np.array(cv["totaal_p05"]) / 1e3, np.array(cv["totaal_p95"]) / 1e3,
                        color=kleur(c), alpha=BAND_ALPHA, linewidth=0)
        ax.plot(x, np.array(cv["totaal_gem"]) / 1e3, color=kleur(c), lw=1.6)
        ax.plot(x, np.array(cv["winkel_gem"]) / 1e3, color=WINKEL, lw=1, ls="--")
        h = cv["huidig"] / 1e3
        yh = np.interp(h, x, np.array(cv["totaal_gem"]) / 1e3)
        ax.plot(h, yh, "o", color=INK, ms=5, mec="white", mew=1)
        ax.set_title(L[c], fontsize=8, pad=3)
        ax.tick_params(labelsize=7)
    for ax in axs.flat[n:]:
        ax.axis("off")
    fig.text(0, -0.02, "x: besteding per week (€ duizend) · y: extra omzet per week (€ duizend) · doorgetrokken = "
                       "winkel + online met 90%-band · gestippeld = alleen winkel · punt = huidige gemiddelde besteding",
             fontsize=7.5, color=MUTED)
    fig.tight_layout()
    save(fig, "f09_responscurves")


# 10. halfwaardetijd ---------------------------------------------------------------------
def halfwaarde():
    cs = sorted(A["kanalen"], key=lambda c: K[c]["halfwaarde_weken"]["med"])
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    for yi, c in enumerate(cs):
        r = K[c]["halfwaarde_weken"]
        ax.plot([r["p05"], r["p95"]], [yi, yi], color=kleur(c), lw=2.2, alpha=0.45, solid_capstyle="round")
        ax.plot(r["med"], yi, "o", color=kleur(c), ms=6, mec="white", mew=1.2)
        ax.text(r["p95"] + 0.1, yi, num(r["med"], 1) + " wk", va="center", fontsize=7.5)
    ax.set_yticks(range(len(cs)), [L[c] for c in cs])
    ax.set_xlabel("halfwaardetijd: na hoeveel weken is de helft van het effect uitgewerkt (90%-interval)")
    ax.grid(axis="y", visible=False)
    save(fig, "f10_halfwaarde")


# 11. gemiddelde vs marginale ROAS --------------------------------------------------------
def mroas():
    cs = sorted(PAID, key=lambda c: K[c]["mroas_totaal"]["med"])
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    for yi, c in enumerate(cs):
        a = K[c]["roas_totaal_laatste_jaar"]["med"]
        m = K[c]["mroas_totaal"]["med"]
        ax.plot([m, a], [yi, yi], color=GRID, lw=2.5, zorder=1)
        ax.plot(a, yi, "o", color="white", mec=kleur(c), mew=1.6, ms=6, zorder=2)
        ax.plot(m, yi, "o", color=kleur(c), mec="white", mew=1.2, ms=6.5, zorder=3)
        ax.text(max(a, m) + 0.15, yi, f"{num(m, 1)} (extra euro) · {num(a, 1)} (gemiddeld)", va="center", fontsize=7)
    ax.axvline(1, color=INK, lw=0.8, ls=":")
    ax.set_yticks(range(len(cs)), [L[c] for c in cs])
    ax.set_xlabel("omzet per euro: dicht = de vólgende euro (marginaal), open = gemiddeld over het laatste jaar")
    ax.set_xlim(0, max(max(K[c]["roas_totaal_laatste_jaar"]["med"], K[c]["mroas_totaal"]["med"]) for c in cs) * 1.6)
    ax.grid(axis="y", visible=False)
    save(fig, "f11_mroas")


# 12. platform tegenover MMM --------------------------------------------------------------
def platform():
    P = A["platform"]
    cs = [c for c in ("meta", "search_generic", "shopping_pmax", "search_brand", "affiliate")]
    fig, ax = plt.subplots(figsize=(6.6, 2.8))
    for yi, c in enumerate(cs[::-1]):
        p = P[c]["platform_roas"]
        ax.plot(p, yi + 0.15, "s", color=MUTED, ms=6)
        ax.text(p + 0.25, yi + 0.15, f"platform {num(p, 1)}", va="center", fontsize=7.5, color=MUTED)
        if P[c]["mmm_roas_totaal"]:
            r = P[c]["mmm_roas_totaal"]
            ax.plot([r["p05"], r["p95"]], [yi - 0.15] * 2, color=RED, lw=2, alpha=0.45)
            ax.plot(r["med"], yi - 0.15, "o", color=RED, ms=6, mec="white")
            ax.text(r["p95"] + 0.25, yi - 0.15, f"MMM {num(r['med'], 1)}", va="center", fontsize=7.5, color=RED)
        else:
            ax.text(0.2, yi - 0.15, "MMM: niet als oorzaak gemodelleerd", va="center", fontsize=7.5, color=RED)
    ax.set_yticks(range(len(cs)), [L[c] for c in cs[::-1]])
    ax.set_xlabel("omzet per euro: wat het platform zelf meldt (grijs) en wat het MMM schat, winkel + online (rood)")
    ax.grid(axis="y", visible=False)
    save(fig, "f12_platform")


# 13. budgetladder ------------------------------------------------------------------------
def ladder():
    S = A["budget"]["scenarios"]
    labels = {0.1: "±10%", 0.25: "±25%", 0.5: "±50%", None: "0–2×"}
    fig, axs = plt.subplots(1, 3, figsize=(6.8, 2.8), sharey=True)
    for ax, tf in zip(axs, (0.9, 1.0, 1.1)):
        ss = [s for s in S if abs(s["budgetfactor"] - tf) < 1e-9]
        for xi, s in enumerate(ss):
            e = s["extra_omzet"]
            ax.bar(xi, e["med"] / 1e6, color=RED if tf == 1.0 else "#B9B3AB", width=0.6)
            ax.plot([xi, xi], [e["p05"] / 1e6, e["p95"] / 1e6], color=INK, lw=1)
            ax.text(xi, max(e["p95"], 0) / 1e6 + 0.15, num(e["med"] / 1e6, 1), ha="center", fontsize=7.5)
        if tf != 1.0:
            nr = A["budget"]["naar_rato"][str(tf)]
            ax.axhline(nr["med"] / 1e6, color=MUTED, lw=1, ls="--")
            ax.text(3.4, nr["med"] / 1e6, "naar rato", fontsize=7, color=MUTED, ha="right", va="bottom")
        ax.axhline(0, color=INK, lw=0.8)
        ax.set_xticks(range(len(ss)), [labels[s["vangrail"]] for s in ss])
        ax.set_title({0.9: "Budget −10%", 1.0: "Zelfde budget", 1.1: "Budget +10%"}[tf], fontsize=9)
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("extra omzet per jaar t.o.v. nu (€ mln)")
    fig.text(0.5, -0.03, "vangrail = hoeveel elk kanaal maximaal mag veranderen · lijntje = 90%-interval",
             ha="center", fontsize=7.5, color=MUTED)
    fig.tight_layout()
    save(fig, "f13_budgetladder")


# 14. huidige vs aanbevolen verdeling -----------------------------------------------------
def allocatie(g=0.25):
    s = [x for x in A["budget"]["scenarios"] if x["budgetfactor"] == 1.0 and x["vangrail"] == g][0]
    cur = A["budget"]["huidig_besteding"]
    cs = sorted(PAID, key=lambda c: s["factor"][c])
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    for yi, c in enumerate(cs):
        a, b = cur[c] / 1e6, s["besteding"][c] / 1e6
        ax.annotate("", xy=(b, yi), xytext=(a, yi),
                    arrowprops=dict(arrowstyle="-|>", color=kleur(c), lw=1.4, shrinkA=3, shrinkB=0))
        ax.plot(a, yi, "o", color="white", mec=MUTED, mew=1.2, ms=5)
        d = s["factor"][c] - 1
        ax.text(max(a, b) + 0.08, yi, (f"+{d:.0%}" if d > 0.005 else f"{d:.0%}" if d < -0.005 else "gelijk")
                .replace(".", ","), va="center", fontsize=7.5)
    ax.set_yticks(range(len(cs)), [L[c] for c in cs])
    ax.set_xlabel("besteding per jaar (€ mln): open punt = nu, pijlpunt = voorstel (zelfde budget, max. ±25% per kanaal)")
    ax.grid(axis="y", visible=False)
    save(fig, "f14_allocatie")


# 15. controles en seizoen ----------------------------------------------------------------
def seizoen():
    fig, ax = plt.subplots(figsize=(6.6, 2.4))
    for naam, kl in (("winkel", WINKEL), ("online", ONLINE)):
        dd = A["decompositie"][naam]
        d = datum(dd["datum"])
        s = pd.Series(np.array(dd["seizoen"]) / 1e3, index=d)
        jaar = s[s.index.year == 2025]
        ax.plot(jaar.index.day_of_year, jaar.values, color=kl, lw=1.6, label=f"{naam}omzet" if naam == "winkel" else "online omzet")
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xticks([1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335],
                  ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"])
    ax.set_ylabel("t.o.v. jaargemiddelde (€ duizend/week)")
    ax.legend(loc="upper right")
    save(fig, "f15_seizoen")


def controls():
    C = A["controls"]["winkel"]
    lab = {"korting_basis_pct_z": "Vaste korting (+1 sd)", "extra_korting_pct_z": "Extra actiekorting (+1 sd)",
           "black_friday_week": "Black Friday-week", "winkels_nl_z": "Aantal winkels (+1 sd)",
           "consumentenvertrouwen_grote_aankopen_z": "Consumentenvertrouwen (+1 sd)",
           "prijsindex_woninginrichting_z": "Prijsindex woninginrichting (+1 sd)",
           "temperatuur_gem_z": "Temperatuur (+1 sd)", "feestdag_week": "Week met feestdag",
           "schoolvakantie_aandeel": "Schoolvakantie (hele week)", "salarisweek": "Salarisweek",
           "trend_z": "Trend (+1 sd, ca. 1,2 jaar)", "concurrent_mediadruk_z": "Mediadruk concurrenten (+1 sd)"}
    cs = sorted(C, key=lambda k: C[k]["med"])
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    for yi, k in enumerate(cs):
        r = C[k]
        col = WINKEL
        ax.plot([r["p05"] / 1e3, r["p95"] / 1e3], [yi] * 2, color=col, lw=2.2, alpha=0.45)
        ax.plot(r["med"] / 1e3, yi, "o", color=col, ms=6, mec="white")
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_yticks(range(len(cs)), [lab.get(k, k) for k in cs])
    ax.set_xlabel("effect op de winkelomzet per week (€ duizend), 90%-interval")
    ax.grid(axis="y", visible=False)
    save(fig, "f16_controls")


def cv():
    C = A.get("cv")
    if not C:
        return
    folds = C.get("folds") or []
    if not folds or "forecast" not in folds[0]:
        return
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    f = A["fit"]["winkel"]["reeks"]
    ax.plot(datum(f["datum"]), np.array(f["werkelijk"]) / 1e6, color=INK, lw=0.8, label="werkelijk")
    for i, fo in enumerate(folds):
        fc = fo["forecast"]
        ax.fill_between(datum(fc["date"]), np.array(fc["p05"]) / 1e6, np.array(fc["p95"]) / 1e6,
                        color=RED, alpha=0.18, linewidth=0)
        ax.plot(datum(fc["date"]), np.array(fc["mean"]) / 1e6, color=RED, lw=1.6,
                label="voorspelling (niet gezien)" if i == 0 else None)
        ax.axvline(datum([fc["date"][0]])[0], color=MUTED, lw=0.6, ls=":")
    fmt_tijd(ax)
    ax.set_ylabel("winkelomzet per week (€ mln)")
    ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.15))
    save(fig, "f17_cv")


# kanaalpagina's ---------------------------------------------------------------------------
def kanaalpaginas():
    w = A["weekreeks"]
    d = datum(w["datum"])
    for c in A["kanalen"]:
        fig = plt.figure(figsize=(6.8, 3.9))
        gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.15], hspace=0.55, wspace=0.28)
        ax1 = fig.add_subplot(gs[0, :])
        ax1.fill_between(d, np.array(w[c]) / 1e3, color=kleur(c), linewidth=0, alpha=0.9)
        ax1.set_title("Besteding per week" + (" (verzonden e-mails, duizend)" if c == "email_sends" else " (€ duizend)"),
                      fontsize=8.5)
        fmt_tijd(ax1)
        ax2 = fig.add_subplot(gs[1, 0])
        bw = np.array(A["bijdrage_week"][c]["winkel"]) / 1e3
        bo = np.array(A["bijdrage_week"][c]["online"]) / 1e3
        ax2.stackplot(d, bw, bo, colors=[WINKEL, ONLINE], linewidth=0, labels=["winkel", "online"])
        ax2.set_title("Extra omzet per week (€ duizend)", fontsize=8.5)
        ax2.xaxis.set_major_locator(mdates.YearLocator())
        ax2.xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
        ax2.legend(loc="lower right", bbox_to_anchor=(1.0, 0.98), fontsize=7, ncol=2, handlelength=1.0, borderaxespad=0)
        ax3 = fig.add_subplot(gs[1, 1])
        if c in A["curves"]:
            cv = A["curves"][c]
            x = np.array(cv["week_besteding"]) / 1e3
            ax3.fill_between(x, np.array(cv["totaal_p05"]) / 1e3, np.array(cv["totaal_p95"]) / 1e3,
                             color=kleur(c), alpha=BAND_ALPHA, linewidth=0)
            ax3.plot(x, np.array(cv["totaal_gem"]) / 1e3, color=kleur(c), lw=1.6)
            h = cv["huidig"] / 1e3
            ax3.plot(h, np.interp(h, x, np.array(cv["totaal_gem"]) / 1e3), "o", color=INK, ms=5, mec="white")
            ax3.set_title("Responscurve (€ duizend per week)", fontsize=8.5)
            ax3.set_xlabel("besteding per week", fontsize=7.5)
        else:
            ax3.axis("off")
            ax3.text(0, 0.5, "E-mail heeft geen besteding in euro's;\nhet effect staat links.", fontsize=8, color=MUTED)
        for ax in (ax1, ax2, ax3):
            ax.tick_params(labelsize=7)
        save(fig, f"kanaal_{c}")


def main():
    omzet_per_jaar(); mediamix(); besteding_tijd()
    fit("winkel", WINKEL); fit("online", ONLINE)
    decompositie("winkel"); decompositie("online")
    bijdrage(); roas(); aandeel_winkel(); curves(); halfwaarde(); mroas(); platform()
    ladder(); allocatie(); seizoen(); controls(); cv(); kanaalpaginas()
    print("grafieken:", len(list(FIG.glob("*.png"))))


if __name__ == "__main__":
    main()
