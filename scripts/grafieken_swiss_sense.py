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
import numpy as np
from matplotlib.ticker import MaxNLocator  # noqa: E402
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


from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
import matplotlib.patheffects as pe  # noqa: E402
import textwrap  # noqa: E402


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


# --- legenda-onderdelen ---------------------------------------------------------------------
def h_punt(label, kl=INK):
    return Line2D([], [], marker="o", ls="", color=kl, mec="white", ms=6, label=label)


def h_openpunt(label, kl=INK):
    return Line2D([], [], marker="o", ls="", color="white", mec=kl, mew=1.6, ms=6, label=label)


def h_lijn(label, kl=INK, lw=1.6, ls="-", alpha=1.0):
    return Line2D([], [], color=kl, lw=lw, ls=ls, alpha=alpha, label=label)


def h_vlak(label, kl, alpha=1.0):
    return Patch(color=kl, alpha=alpha, lw=0, label=label)


H_ON, H_OFF = h_vlak("online activiteit", RED), h_vlak("offline media", OFF)
H_EEN = h_lijn("€ 1 terug (break-even op omzet)", INK, 0.9, ":")


def save(fig, naam, uitleg=None):
    """Sla op; zet eventueel een korte definitie in grijs onder de hele figuur."""
    if uitleg:
        fig.canvas.draw()
        bb = fig.get_tightbbox(fig.canvas.get_renderer())
        x, y = bb.x0 / fig.get_figwidth(), bb.y0 / fig.get_figheight()
        breedte = int(118 * fig.get_figwidth() / 6.8)
        fig.text(x, y - 0.012, "\n".join(textwrap.fill(r, breedte) for r in uitleg.split("\n")),
                 fontsize=7, color=MUTED, va="top", ha="left", linespacing=1.35)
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
    ax.bar(x, d.omzet_winkel / 1e6, color=WINKEL, width=0.55, label="winkelomzet")
    ax.bar(x, d.omzet_online / 1e6, bottom=d.omzet_winkel / 1e6, color=ONLINE, width=0.55,
           label="online omzet", edgecolor="white", linewidth=1.5)
    for i, r in enumerate(d.itertuples()):
        tot = (r.omzet_winkel + r.omzet_online) / 1e6
        ax.text(i, tot + 3, f"€ {num(tot, 0)} mln", ha="center", fontsize=8, fontweight=700)
        ax.text(i, r.omzet_winkel / 2e6, f"{r.omzet_winkel / (r.omzet_winkel + r.omzet_online):.0%}".replace(".", ","),
                ha="center", color="white", fontsize=8, fontweight=700)
    ax.set_xticks(x, d.j.astype(str))
    ax.set_xlabel("jaar")
    ax.set_ylabel("omzet per jaar (€ mln)")
    ax.set_ylim(0, d[["omzet_winkel", "omzet_online"]].sum(axis=1).max() / 1e6 * 1.15)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.12))
    save(fig, "f01_omzet_per_jaar",
         "Percentage in de balk = deel van de jaaromzet dat in de winkels wordt verkocht. "
         "Bedrag boven de balk = totale omzet (winkel + online).")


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
    ax.set_ylabel("kanaal")
    ax.set_xlabel("gemiddelde besteding per jaar, 2023–2026 (€ mln)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(vals) / 1e6 * 1.35)
    ax.legend(handles=[H_ON, H_OFF, h_vlak("lichter: niet als oorzaak in het model", RED, 0.35)],
              loc="lower right")
    save(fig, "f02_mediamix",
         "Besteding = mediabudget per jaar. Merkzoeken en affiliate staan lichter: hun besteding volgt de vraag "
         "(wie al wil kopen, klikt erop), dus ze zitten niet als oorzaak in het model.")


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
    fig.legend(handles=[H_ON, H_OFF], loc="lower right", bbox_to_anchor=(0.98, 0.06), fontsize=8)
    fig.supxlabel("week", fontsize=8, color=MUTED)
    fig.supylabel("besteding per week (€ duizend)", fontsize=8, color=MUTED)
    fig.tight_layout(h_pad=0.8)
    save(fig, "f03_besteding_tijd",
         "Elk paneel heeft een eigen schaal op de y-as: vergelijk de vorm (wanneer en hoe vaak), niet de hoogte.")


# 4. fit ---------------------------------------------------------------------------------
def fit(naam, kleur_):
    f = A["fit"][naam]["reeks"]
    d = datum(f["datum"])
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    ax.fill_between(d, np.array(f["p05"]) / 1e6, np.array(f["p95"]) / 1e6, color=kleur_, alpha=BAND_ALPHA,
                    linewidth=0, label="90%-band van het model")
    ax.plot(d, np.array(f["model"]) / 1e6, color=kleur_, lw=1.6, label="model (middenschatting)")
    ax.plot(d, np.array(f["werkelijk"]) / 1e6, color=INK, lw=0.9, ls=(0, (2, 1.5)), label="werkelijke omzet")
    ax.set_xlabel("week")
    ax.set_ylabel(f"{'winkel' if naam == 'winkel' else 'online '}omzet per week (€ mln)")
    fmt_tijd(ax)
    ax.legend(ncol=3, loc="upper left", bbox_to_anchor=(0, 1.15))
    save(fig, f"f04_fit_{naam}",
         "90%-band = volgens het model ligt de werkelijke omzet van een week met 90% zekerheid hierbinnen. "
         "Hoe dichter de stippellijn bij de gekleurde lijn ligt, hoe beter het model de omzet verklaart.")


# 5. decompositie ------------------------------------------------------------------------
def decompositie(naam):
    dd = A["decompositie"][naam]
    d = datum(dd["datum"])
    b, off, on = (np.array(dd[k]) / 1e6 for k in ("basis", "offline", "online"))
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.stackplot(d, b, off, on, colors=[BASIS, OFF, RED], linewidth=0,
                 labels=["basis (zonder media)", "offline media", "online activiteiten"])
    ax.plot(d, np.array(dd["werkelijk"]) / 1e6, color=INK, lw=0.7, ls=(0, (2, 1.5)), label="werkelijke omzet")
    ax.set_xlabel("week")
    ax.set_ylabel(f"{'winkel' if naam == 'winkel' else 'online '}omzet per week (€ mln)")
    fmt_tijd(ax)
    ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, 1.16))
    save(fig, f"f05_decompositie_{naam}",
         "Basis = omzet die er ook zonder reclame was geweest (seizoen, winkels, acties, trend). De lagen zijn "
         "gestapeld en tellen op tot de omzet volgens het model (middenschatting).")


# 6. bijdrage per kanaal: winkel + online -----------------------------------------------
def bijdrage():
    cs = sorted(A["kanalen"], key=lambda c: K[c]["bijdrage_totaal_per_jaar"]["med"])
    grens = 16.0
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    for yi, c in enumerate(cs):
        t = K[c]["bijdrage_totaal_per_jaar"]
        tot = t["med"] / 1e6
        aw = K[c]["aandeel_winkel"]["med"]
        w, o = tot * aw, tot * (1 - aw)
        ax.barh(yi, w, color=WINKEL, height=0.62)
        ax.barh(yi, o, left=w, color=ONLINE, height=0.62, edgecolor="white", linewidth=1.2)
        hi = min(t["p95"] / 1e6, grens)
        ax.plot([t["p05"] / 1e6, hi], [yi, yi], color=INK, lw=0.9)
        ax.plot([t["p05"] / 1e6] * 2, [yi - 0.12, yi + 0.12], color=INK, lw=0.9)
        if t["p95"] / 1e6 > grens:
            ax.text(grens + 0.2, yi, f"{eur(t['med'])}  (bovengrens {num(t["p95"] / 1e6, 1)})", va="center", fontsize=7)
        else:
            ax.plot([hi] * 2, [yi - 0.12, yi + 0.12], color=INK, lw=0.9)
            ax.text(hi + 0.25, yi, eur(t["med"]), va="center", fontsize=7.5)
    ax.set_xlim(0, grens * 1.32)
    ax.set_yticks(range(len(cs)), [L[c] for c in cs])
    ax.set_ylabel("kanaal")
    ax.set_xlabel("extra omzet per jaar door het kanaal (€ mln)")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[h_vlak("in de winkel", WINKEL), h_vlak("online", ONLINE), h_lijn("90%-interval van het totaal", INK, 0.9)],
              loc="lower right")
    save(fig, "f06_bijdrage_kanaal",
         "Extra omzet = omzet die er zonder dit kanaal niet was geweest (middenschatting, gemiddeld per jaar). "
         "90%-interval: we zijn 90% zeker dat de echte waarde hierbinnen ligt. 'Bovengrens' = het interval loopt "
         "verder dan de as.")


# 7. ROAS met interval -------------------------------------------------------------------
def roas():
    cs = sorted(PAID, key=lambda c: K[c]["roas_totaal"]["med"])
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 4.0), sharey=True)
    for ax, key, titel in ((axs[0], "roas_winkel", "Alleen winkelomzet"), (axs[1], "roas_totaal", "Winkel + online")):
        grens = 7.0  # lange staarten afkappen, anders wordt de rest onleesbaar
        for yi, c in enumerate(cs):
            r = K[c][key]
            hi = min(r["p95"], grens)
            ax.plot([r["p05"], hi], [yi, yi], color=kleur(c), lw=2.2, solid_capstyle="round", alpha=0.45)
            ax.plot(r["med"], yi, "o", color=kleur(c), ms=6, mec="white", mew=1.2)
            if r["p95"] > grens:
                ax.text(grens + 0.1, yi, f"{num(r['med'], 1)}  (bovengrens {num(r["p95"], 1)})", va="center", fontsize=7)
            else:
                ax.text(hi + 0.15, yi, num(r["med"], 1), va="center", fontsize=7.5)
        ax.axvline(1, color=INK, lw=0.8, ls=":")
        ax.set_title(titel, fontsize=9)
        ax.set_xlim(0, grens * 1.45)
        ax.set_xlabel("ROAS (€ omzet per € besteding)", fontsize=8)
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(range(len(cs)), [L[c] for c in cs])
    axs[0].set_ylabel("kanaal")
    fig.tight_layout()
    fig.legend(handles=[h_punt("middenschatting"), h_lijn("90%-interval", MUTED, 2.2, alpha=0.6), H_EEN, H_ON, H_OFF],
               loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=7.5)
    save(fig, "f07_roas",
         "ROAS = omzet per uitgegeven euro. Links telt alleen de winkelomzet, rechts winkel + online samen. "
         "Rechts van de stippellijn levert het kanaal meer omzet op dan het kost (omzet, geen marge).")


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
    ax.set_ylabel("kanaal")
    ax.set_xlim(0, 100)
    ax.set_xlabel("deel van de extra omzet van het kanaal (%)")
    ax.grid(axis="y", visible=False)
    wit = Line2D([], [], color="white", lw=1.4, label="90%-interval (witte lijn)",
                 path_effects=[pe.Stroke(linewidth=3.2, foreground=WINKEL), pe.Normal()])
    ax.legend(handles=[h_vlak("in de winkel", WINKEL), h_vlak("online", ONLINE), wit],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
    save(fig, "f08_aandeel_winkel",
         "Per kanaal: welk deel van de extra omzet in de winkel wordt verkocht en welk deel online. "
         "Het getal links is het deel in de winkel (middenschatting).")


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
    fig.supxlabel("besteding per week (€ duizend)", fontsize=8, color=MUTED)
    fig.supylabel("extra omzet per week (€ duizend)", fontsize=8, color=MUTED)
    fig.tight_layout()
    fig.legend(handles=[h_lijn("winkel + online (rood = online, zwart = offline)", RED),
                        h_vlak("90%-band", RED, BAND_ALPHA), h_lijn("alleen winkel", WINKEL, 1, "--"),
                        h_punt("huidig gemiddeld weekbudget")],
               loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=7.5)
    save(fig, "f09_responscurves",
         "Responscurve = hoeveel extra omzet per week het kanaal oplevert bij elk weekbudget. Hoe meer de curve "
         "afvlakt, hoe minder de volgende euro oplevert (verzadiging). Elk paneel heeft een eigen schaal.")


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
    ax.set_ylabel("kanaal")
    ax.set_xlabel("halfwaardetijd (weken)")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[h_punt("middenschatting"), h_lijn("90%-interval", MUTED, 2.2, alpha=0.6), H_ON, H_OFF],
              loc="lower right", fontsize=7.5)
    save(fig, "f10_halfwaarde",
         "Halfwaardetijd = na hoeveel weken de helft van het effect van een reclameweek binnen is. "
         "Kort = snel resultaat; lang = de reclame werkt nog weken door.")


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
    ax.set_ylabel("kanaal")
    ax.set_xlabel("€ omzet per € besteding (winkel + online, middenschatting)")
    ax.set_xlim(0, max(max(K[c]["roas_totaal_laatste_jaar"]["med"], K[c]["mroas_totaal"]["med"]) for c in cs) * 1.6)
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[h_punt("marginale ROAS: de vólgende euro"), h_openpunt("gemiddelde ROAS, laatste jaar"), H_EEN],
              loc="lower right", fontsize=7.5)
    save(fig, "f11_mroas",
         "Marginale ROAS (mROAS) = wat de vólgende euro oplevert bij het huidige budget. Gemiddelde ROAS = wat elke "
         "euro gemiddeld opleverde. Boven € 1 levert extra budget meer omzet op dan het kost (omzet, geen marge).")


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
    ax.set_ylabel("kanaal")
    ax.set_xlabel("ROAS (€ omzet per € besteding)")
    ax.grid(axis="y", visible=False)
    lo, hi = ax.get_ylim()
    ax.set_ylim(min(lo, hi) - 0.5, max(lo, hi)) if lo < hi else ax.set_ylim(lo + 0.5, hi)
    ax.legend(handles=[Line2D([], [], marker="s", ls="", color=MUTED, ms=6, label="wat het platform zelf meldt"),
                       h_punt("MMM, middenschatting", RED), h_lijn("MMM, 90%-interval", RED, 2, alpha=0.45)],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=7.5)
    save(fig, "f12_platform",
         "Platform-ROAS = wat Google of Meta zelf rapporteert: alleen online verkopen die het platform kan volgen. "
         "MMM-ROAS = winkel + online, inclusief verkopen die het platform niet ziet.")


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
        ax.axhline(0, color=INK, lw=0.8)
        ax.set_xticks(range(len(ss)), [labels[s["vangrail"]] for s in ss])
        ax.set_title({0.9: "Budget −10%", 1.0: "Zelfde budget", 1.1: "Budget +10%"}[tf], fontsize=9)
        ax.set_xlabel("vangrail per kanaal", fontsize=8)
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("extra omzet per jaar t.o.v. nu (€ mln)")
    fig.tight_layout()
    fig.legend(handles=[h_vlak("extra omzet, middenschatting (rood = zelfde budget)", "#B9B3AB"),
                        h_lijn("90%-interval", INK, 1), h_lijn("naar rato: alle kanalen evenveel omhoog/omlaag", MUTED, 1, "--")],
               loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=7.5)
    save(fig, "f13_budgetladder",
         "Vangrail = hoeveel elk kanaal maximaal mag veranderen ten opzichte van nu; 0–2× = elk kanaal tussen nul "
         "en het dubbele. Extra omzet = verschil met de huidige verdeling.")


# 14. huidige vs aanbevolen verdeling -----------------------------------------------------
def allocatie():
    # zelfde keuze als het rapport: de grootste stap (10% of 25%) met >= 90% kans op verbetering
    kand = [x for x in A["budget"]["scenarios"] if x["budgetfactor"] == 1.0 and x["vangrail"] in (0.1, 0.25)]
    kand.sort(key=lambda x: x["vangrail"])
    goed = [x for x in kand if x["kans_beter"] >= 0.9]
    s = goed[-1] if goed else kand[0]
    g = s["vangrail"]
    cur = A["budget"]["huidig_besteding"]
    cs = sorted(PAID, key=lambda c: s["besteding"][c] - cur[c])
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    for yi, c in enumerate(cs):
        d = (s["besteding"][c] - cur[c]) / 1e3
        ax.barh(yi, d, color=RED if d > 0 else "#B9B3AB", height=0.62)
        f = s["factor"][c] - 1
        tekst = (f"+{f:.0%}" if f > 0.005 else f"{f:.0%}" if f < -0.005 else "gelijk").replace(".", ",")
        tekst += f"  ({'+' if d > 0 else '−'}€ {abs(d):,.0f}k)".replace(",", ".")
        ax.text(d + (8 if d >= 0 else -8), yi, tekst, va="center", ha="left" if d >= 0 else "right", fontsize=7.2)
    ax.axvline(0, color=INK, lw=0.8)
    lim = max(abs((s["besteding"][c] - cur[c]) / 1e3) for c in cs) * 1.9
    ax.set_xlim(-lim, lim)
    ax.set_yticks(range(len(cs)), [L[c] for c in cs])
    ax.set_ylabel("kanaal")
    ax.set_xlabel("verandering in besteding per jaar (€ duizend)")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[h_vlak("meer budget", RED), h_vlak("minder budget", "#B9B3AB")], loc="lower right")
    save(fig, "f14_allocatie",
         f"Aanbevolen verschuiving bij hetzelfde totaalbudget, met maximaal ±{g:.0%} per kanaal. Percentage = "
         "verandering ten opzichte van de huidige besteding van dat kanaal.")


# 15. controles en seizoen ----------------------------------------------------------------
def seizoen():
    fig, ax = plt.subplots(figsize=(6.6, 2.4))
    for naam, kl in (("winkel", WINKEL), ("online", ONLINE)):
        dd = A["decompositie"][naam]
        d = datum(dd["datum"])
        s = pd.Series(np.array(dd["seizoen"]) / 1e3, index=d)
        jaar = s[s.index.year == 2025]
        jaar = jaar - jaar.mean()   # seizoen = maandniveaus + golf; t.o.v. het jaargemiddelde
        ax.plot(jaar.index.day_of_year, jaar.values, color=kl, lw=1.6, label=f"{naam}omzet" if naam == "winkel" else "online omzet")
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xticks([1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335],
                  ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"])
    ax.set_xlabel("maand (seizoenspatroon van 2025)")
    ax.set_ylabel("t.o.v. jaargemiddelde (€ duizend/week)")
    ax.legend(loc="upper right")
    save(fig, "f15_seizoen",
         "Seizoenspatroon zoals het model het schat: hoeveel de omzet per week boven (positief) of onder (negatief) "
         "het jaargemiddelde ligt, los van media en acties.")


def trends():
    """Omzet per maand naast de zoekinteresse in 'swiss sense' (Google Trends), beide geïndexeerd."""
    t = pd.read_csv(ROOT / "data" / "demo" / "bronnen" / "google_trends_swiss_sense_nl.csv")
    t.columns = ["maand", "index"]
    t["maand"] = pd.to_datetime(t["maand"])
    w = A["weekreeks"]
    df = pd.DataFrame({"d": datum(w["datum"]), "o": np.array(A["fit"]["winkel"]["reeks"]["werkelijk"])
                       + np.array(A["fit"]["online"]["reeks"]["werkelijk"])})
    df["maand"] = (df.d + pd.Timedelta(days=3)).dt.to_period("M").dt.to_timestamp()
    m = df.groupby("maand").o.mean().to_frame().join(t.set_index("maand"))
    m = m[(m.index >= "2023-01-01") & (m.index < "2026-12-01")]
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    ax.plot(m.index, 100 * m["index"] / m["index"].mean(), color=MUTED, lw=1.4, ls="--",
            label="zoekinteresse 'swiss sense' (Google Trends)")
    ax.plot(m.index, 100 * m.o / m.o.mean(), color=INK, lw=2.0, label="omzet per week, gemiddeld per maand")
    for x, y_, tekst in ((pd.Timestamp("2025-01-01"), None, "januarisale"),
                         (pd.Timestamp("2025-08-01"), None, "augustus"),
                         (pd.Timestamp("2025-11-01"), None, "Black Friday")):
        ax.annotate(tekst, (x, 100 * m.loc[x, "index"] / m["index"].mean()), textcoords="offset points",
                    xytext=(0, 7), ha="center", fontsize=7, color=INK,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    fmt_tijd(ax)
    ax.set_xlabel("maand")
    ax.set_ylabel("index (gemiddelde = 100)")
    ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.18))
    save(fig, "f00_trends",
         "Index 100 = het gemiddelde over de hele periode; 150 = anderhalf keer zo hoog. De zoekinteresse is echte "
         "Google Trends-data; de omzet is synthetisch en daarop afgestemd.")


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
    ax.set_ylabel("factor")
    ax.set_xlabel("effect op de winkelomzet per week (€ duizend)")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[h_punt("middenschatting", WINKEL), h_lijn("90%-interval", WINKEL, 2.2, alpha=0.45)],
              loc="lower right", fontsize=7.5)
    save(fig, "f16_controls",
         "Effect = hoeveel de winkelomzet per week verandert als de factor één gebruikelijke schommeling hoger is "
         "(+1 sd = één standaardafwijking), of in een week met die eigenschap. Rechts van 0 = meer omzet.")


def cv():
    C = A.get("cv")
    if not C:
        return
    folds = C.get("folds") or []
    if not folds or "forecast" not in folds[0]:
        return
    fig, ax = plt.subplots(figsize=(6.8, 2.6))
    f = A["fit"]["winkel"]["reeks"]
    ax.plot(datum(f["datum"]), np.array(f["werkelijk"]) / 1e6, color=INK, lw=0.8, label="werkelijke omzet")
    for i, fo in enumerate(folds):
        fc = fo["forecast"]
        ax.fill_between(datum(fc["date"]), np.array(fc["p05"]) / 1e6, np.array(fc["p95"]) / 1e6,
                        color=RED, alpha=0.18, linewidth=0, label="90%-band voorspelling" if i == 0 else None)
        ax.plot(datum(fc["date"]), np.array(fc["mean"]) / 1e6, color=RED, lw=1.6,
                label="voorspelling (weken niet gezien)" if i == 0 else None)
        ax.axvline(datum([fc["date"][0]])[0], color=MUTED, lw=0.6, ls=":",
                   label="start van een voorspelronde" if i == 0 else None)
    fmt_tijd(ax)
    ax.set_xlabel("week")
    ax.set_ylabel("winkelomzet per week (€ mln)")
    ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.22), fontsize=7.5)
    save(fig, "f17_cv",
         "Cross-validatie: het model kreeg alleen de weken vóór een stippellijn te zien en moest de 13 weken erna "
         "voorspellen. Hoe dichter de rode lijn bij de zwarte, hoe beter het model weken voorspelt die het niet kent.")


# kanaalpagina's ---------------------------------------------------------------------------
def kanaalpaginas():
    w = A["weekreeks"]
    d = datum(w["datum"])
    lmax = A["l_max"]
    for c in A["kanalen"]:
        email = c == "email_sends"
        kl = kleur(c)
        fig = plt.figure(figsize=(6.8, 6.6))
        gs = fig.add_gridspec(3, 2, height_ratios=[1, 1.15, 1.15], hspace=0.95, wspace=0.32)
        ax1 = fig.add_subplot(gs[0, :])
        ax1.fill_between(d, np.array(w[c]) / 1e3, color=kl, linewidth=0, alpha=0.9)
        ax1.set_title("Verzonden e-mails per week" if email else "Besteding per week", fontsize=8.5)
        ax1.set_ylabel("e-mails (duizend)" if email else "€ duizend", fontsize=7.5)
        ax1.set_xlabel("week", fontsize=7.5)
        fmt_tijd(ax1)
        # extra omzet per week
        ax2 = fig.add_subplot(gs[1, 0])
        bw = np.array(A["bijdrage_week"][c]["winkel"]) / 1e3
        bo = np.array(A["bijdrage_week"][c]["online"]) / 1e3
        ax2.stackplot(d, bw, bo, colors=[WINKEL, ONLINE], linewidth=0, labels=["in de winkel", "online"])
        ax2.set_ylim(0, (bw + bo).max() * 1.35)
        ax2.set_title("Extra omzet per week", fontsize=8.5)
        ax2.set_ylabel("€ duizend", fontsize=7.5)
        ax2.set_xlabel("week", fontsize=7.5)
        ax2.xaxis.set_major_locator(mdates.YearLocator())
        ax2.xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
        ax2.legend(loc="upper left", fontsize=6.5, ncol=2, handlelength=1.0, borderaxespad=0.2)
        # naijleffect: hoe het effect van één week reclame uitdooft
        ax4 = fig.add_subplot(gs[2, 0])
        aq = K[c]["alpha_winkel"]
        lag = np.arange(lmax)

        def gew(a):
            v = a ** lag
            return 100 * v / v.sum()
        ax4.bar(lag, gew(aq["med"]), color=kl, width=0.7, alpha=0.9, label="middenschatting")
        lo, hi = np.minimum(gew(aq["p05"]), gew(aq["p95"])), np.maximum(gew(aq["p05"]), gew(aq["p95"]))
        ax4.vlines(lag, lo, hi, color=INK, lw=0.9, label="90%-interval")
        hw = K[c]["halfwaarde_weken"]["med"]
        ax4.set_title(f"Naijleffect (halfwaardetijd {num(hw, 1)} weken)", fontsize=8.5)
        ax4.set_xlabel("weken na de reclameweek (0 = zelfde week)", fontsize=7.5)
        ax4.set_ylabel("% van het totale effect", fontsize=7.5)
        ax4.set_xlim(-0.6, min(lmax, max(6, int(np.ceil(hw * 4)) + 1)) - 0.4)
        ax4.set_ylim(0, max(hi.max(), 1) * 1.25)
        ax4.grid(axis="x", visible=False)
        ax4.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax4.legend(loc="upper right", fontsize=6.5, handlelength=1.0, borderaxespad=0.2)
        ax3 = fig.add_subplot(gs[1, 1])
        ax5 = fig.add_subplot(gs[2, 1])
        if c in A["curves"]:
            cv_ = A["curves"][c]
            x = np.array(cv_["week_besteding"])
            g, p5, p95 = (np.array(cv_[k]) for k in ("totaal_gem", "totaal_p05", "totaal_p95"))
            ax3.fill_between(x / 1e3, p5 / 1e3, p95 / 1e3, color=kl, alpha=BAND_ALPHA, linewidth=0, label="90%-band")
            ax3.plot(x / 1e3, g / 1e3, color=kl, lw=1.6, label="middenschatting")
            h = cv_["huidig"]
            ax3.plot(h / 1e3, np.interp(h, x, g) / 1e3, "o", color=INK, ms=5, mec="white", label="huidig weekbudget")
            ax3.set_title("Responscurve (winkel + online)", fontsize=8.5)
            ax3.set_xlabel("besteding per week (€ duizend)", fontsize=7.5)
            ax3.set_ylabel("extra omzet/week (€ duizend)", fontsize=7.5)
            ax3.set_ylim(0, p95.max() / 1e3 * 1.05)
            ax3.legend(loc="lower right", fontsize=6.5, handlelength=1.2, borderaxespad=0.2)
            # verzadiging: wat levert de volgende euro op bij elk weekbudget?
            m, m5, m95 = (np.gradient(v, x) for v in (g, p5, p95))
            ax5.fill_between(x / 1e3, np.minimum(m5, m95), np.maximum(m5, m95), color=kl, alpha=BAND_ALPHA,
                             linewidth=0, label="90%-band")
            ax5.plot(x / 1e3, m, color=kl, lw=1.6, label="middenschatting")
            mh = np.interp(h, x, m)
            ax5.plot(h / 1e3, mh, "o", color=INK, ms=5, mec="white", label=f"nu: € {num(mh, 2)}")
            ax5.axhline(1, color=INK, lw=0.8, ls=":", label="€ 1 terug")
            ax5.set_ylim(0, max(np.max(m95[1:]), 1.2) * 1.08)
            ax5.set_title("Verzadiging: wat levert de volgende euro op?", fontsize=8.5)
            ax5.set_xlabel("besteding per week (€ duizend)", fontsize=7.5)
            ax5.set_ylabel("€ omzet per extra €", fontsize=7.5)
            ax5.legend(loc="upper right", fontsize=6.5, handlelength=1.2, borderaxespad=0.2)
        else:
            for ax in (ax3, ax5):
                ax.axis("off")
            ax3.text(0, 0.5, "E-mail heeft geen besteding in euro's,\ndus geen responscurve of verzadiging\nin euro's. "
                     "Het effect staat links.", fontsize=8, color=MUTED)
        for ax in (ax1, ax2, ax3, ax4, ax5):
            ax.tick_params(labelsize=7)
        uitleg = ("Extra omzet = omzet die er zonder dit kanaal niet was geweest. Naijleffect = hoe het effect van één "
                  "reclameweek over die week en de weken erna is verdeeld. 90%-band/-interval: we zijn 90% zeker dat "
                  "de echte waarde hierbinnen ligt.")
        if not email:
            uitleg += (" Responscurve = extra omzet per week bij elk weekbudget. Verzadiging = wat de volgende euro "
                       "oplevert; boven de stippellijn levert extra budget meer omzet op dan het kost.")
        save(fig, f"kanaal_{c}", uitleg)


def main():
    omzet_per_jaar(); mediamix(); besteding_tijd()
    fit("winkel", WINKEL); fit("online", ONLINE)
    decompositie("winkel"); decompositie("online")
    bijdrage(); roas(); aandeel_winkel(); curves(); halfwaarde(); mroas(); platform()
    ladder(); allocatie(); seizoen(); trends(); controls(); cv(); kanaalpaginas()
    print("grafieken:", len(list(FIG.glob("*.png"))))


if __name__ == "__main__":
    main()
