"""PDF-rapport voor data-analisten (Udenhout): grafieken uit het eindmodel + uitleg.

Leest het opgeslagen eindmodel (model.nc, results.json), de CV-folds en de priors, maakt
grafieken met matplotlib en zet die met uitleg in een HTML-pagina, die Chromium (Playwright)
naar PDF omzet.

Draaien:  .venv-mmm/bin/python scripts/rapport_pdf_udenhout.py
Uitvoer:  mmm-workspace/reports/pdf/rapport_data_analisten.pdf (+ figuren en html)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.dates as mdates  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WS = ROOT / "mmm-workspace"
RUN = "2026-12-06_udenhout_final_B"
CV_ID = "2026-12-06T16-22_cv"
CV_VARIANTS = {"A (met leaseprijs)": "2026-12-06T16-13_cv", "B (eindmodel)": "2026-12-06T16-22_cv",
               "C (3 seizoensgolven)": "2026-12-06T16-26_cv"}
OUT = WS / "reports" / "pdf"
FIG = OUT / "figuren"
L_MAX = 18
LAGS = 13  # weken die we tonen

# Meridian-kleuren (licht thema)
INK, MUTED, GRID, AXIS = "#000000", "#6a7785", "#00000014", "#7a8999"
GREEN, PURPLE, ORANGE, BLUE = "#29cc6a", "#9e54e2", "#ee9d24", "#3f75dd"
GREY, GREY_LIGHT, GREEN_TEXT = "#c1cad2", "#e5e5ea", "#008941"

NAMEN = {
    "google_search": "Google Search", "meta": "Meta", "occasionplatforms": "Occasionplatforms",
    "radio": "Radio", "display": "Display", "buitenreclame": "Buitenreclame", "youtube": "YouTube",
    "nieuwsbrief_verzonden": "Nieuwsbrief",
}
PAID = ["occasionplatforms", "google_search", "meta", "display", "youtube", "buitenreclame", "radio"]
ALL_CH = PAID + ["nieuwsbrief_verzonden"]


def stijl() -> None:
    plt.rcParams.update({
        "font.family": "Inter", "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": MUTED,
        "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#ececf0", "grid.linewidth": 0.8, "axes.axisbelow": True,
        "axes.titlesize": 11, "axes.titleweight": "semibold", "axes.titlecolor": INK,
        "axes.titlelocation": "left", "legend.frameon": False, "figure.dpi": 200,
    })


def nl(x: float, dec: int = 0) -> str:
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def save(fig, name: str) -> str:
    path = FIG / f"{name}.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return f"figuren/{name}.png"


def datums(ax, klein: bool = False) -> None:
    if klein:
        ax.xaxis.set_major_locator(mdates.YearLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    else:
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%Y"))


# ---------------------------------------------------------------- data

def laad():
    run = WS / "runs" / RUN
    res = json.loads((run / "results.json").read_text())
    dt = xr.open_datatree(run / "model.nc")
    scale = float(dt["constant_data"]["target_scale"])
    post = dt["posterior"].to_dataset()
    prior = dt["prior"].to_dataset()
    fit = dt["fit_data"].to_dataset().to_dataframe()
    dates = pd.to_datetime(res["series"]["dates"])
    return res, dt, scale, post, prior, fit, dates


def pm(da, dims=("chain", "draw")):
    return da.mean(dims).values


# ---------------------------------------------------------------- figuren

def fig_fit(res, dates):
    s = res["series"]
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.fill_between(dates, s["expected_p05"], s["expected_p95"], color=GREEN, alpha=0.18, lw=0,
                    label="Model, 90%-band")
    ax.plot(dates, s["expected_mean"], color=GREEN_TEXT, lw=1.6, label="Model (gemiddelde)")
    ax.plot(dates, s["actual"], color=INK, lw=1.2, label="Werkelijk")
    miss = pd.Timestamp("2025-06-02")
    ax.axvline(miss, color=ORANGE, lw=1, ls="--")
    ax.annotate("ontbrekende leadweek\n(ingevuld + indicator)", (miss, max(s["actual"])), xytext=(8, -4),
                textcoords="offset points", fontsize=8, color=MUTED, va="top")
    ax.set_ylabel("leads per week")
    datums(ax)
    ax.legend(loc="lower left", ncol=3, fontsize=9)
    return save(fig, "01_fit")


def fig_decompositie(res, dt, scale, post, dates):
    contrib = {ch: np.array(v) for ch, v in res["series"]["contributions"].items()}
    basis = np.array(res["series"]["baseline"])
    groepen = [("Basislijn", basis, GREY),
               ("Occasionplatforms", contrib["occasionplatforms"], GREEN),
               ("Google Search", contrib["google_search"], PURPLE),
               ("Meta", contrib["meta"], ORANGE),
               ("Overige media + nieuwsbrief", sum(contrib[c] for c in
                ["display", "youtube", "radio", "buitenreclame", "nieuwsbrief_verzonden"]), BLUE)]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ys = [g[1] for g in groepen]
    ax.stackplot(dates, *ys, colors=[g[2] for g in groepen], labels=[g[0] for g in groepen],
                 edgecolor="white", linewidth=0.6)
    ax.plot(dates, res["series"]["actual"], color=INK, lw=0.9, label="Werkelijk")
    cum = np.cumsum([y[-8:].mean() for y in ys])
    mids = [(a + b) / 2 for a, b in zip(np.r_[0, cum[:-1]], cum)]
    for i in range(1, len(mids)):  # labels minstens 55 leads uit elkaar
        mids[i] = max(mids[i], mids[i - 1] + 55)
    totaal = sum(v.sum() for v in ys)
    for (naam, y, _), mid in zip(groepen, mids):
        ax.annotate(f"{naam} {nl(y.sum() / totaal * 100)}%", (dates[-1], mid), xytext=(6, 0),
                    textcoords="offset points", fontsize=8.5, va="center", color=INK, annotation_clip=False)
    ax.set_ylabel("leads per week")
    ax.set_ylim(0, None)
    datums(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=6, fontsize=8.5)
    return save(fig, "02_decompositie")


def fig_basislijn(dt, scale, post, dates):
    ctrl = post["control_contribution"].mean(("chain", "draw")).to_pandas() * scale
    seizoen = pm(post["yearly_seasonality_contribution"]) * scale
    intercept = float(post["intercept_contribution"].mean()) * scale
    panelen = [
        ("Startniveau (intercept)", np.full(len(dates), intercept)),
        ("Groeitrend", ctrl["trend"].values),
        ("Seizoen (2 jaargolven)", seizoen),
        ("Showroomacties", ctrl["showroom_actie"].values),
        ("Kerstperiode", ctrl["kerstperiode"].values),
        ("Voorraad + concurrent", (ctrl["voorraad_occasions_geschaald"] + ctrl["concurrent_bestedingen_geschaald"]).values),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(10, 4.6), sharex=True)
    for ax, (titel, y) in zip(axes.flat, panelen):
        ax.axhline(0, color=AXIS, lw=0.8)
        ax.plot(dates, y, color=INK, lw=1.3)
        ax.set_title(titel)
        datums(ax, klein=True)
        ax.tick_params(axis="x", labelsize=7.5)
    axes[0, 0].set_ylabel("leads per week")
    axes[1, 0].set_ylabel("leads per week")
    fig.tight_layout()
    return save(fig, "03_basislijn")


def fig_kanalen_tijd(res, fit, dates):
    fig, axes = plt.subplots(4, 2, figsize=(10, 8.4), sharex=True)
    for ax, ch in zip(axes.flat, ALL_CH):
        y = np.array(res["series"]["contributions"][ch])
        actief = fit[ch].values > 0
        top = max(y.max() * 1.15, 1)
        ax.fill_between(dates, 0, top, where=actief, color=GREY_LIGHT, step="mid", lw=0, label="kanaal actief")
        ax.plot(dates, y, color=GREEN_TEXT, lw=1.3, label="bijdrage (leads/week)")
        ax.set_ylim(0, top)
        ax.set_title(f"{NAMEN[ch]}: {nl(y.sum() / 3)} leads per jaar")
        datums(ax, klein=True)
        ax.tick_params(axis="x", labelsize=7.5)
    h, lab = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=2, fontsize=9, bbox_to_anchor=(0.5, 1.03))
    fig.tight_layout()
    return save(fig, "04_kanalen_tijd")


def gewichten(alpha: np.ndarray) -> np.ndarray:
    lags = np.arange(L_MAX)
    w = alpha[:, None] ** lags[None, :]
    return w / w.sum(axis=1, keepdims=True)


def fig_adstock(post, prior):
    a_post = post["adstock_alpha"].stack(s=("chain", "draw")).transpose("s", "channel")
    a_prior = prior["adstock_alpha"].stack(s=("chain", "draw")).transpose("s", "channel")
    chans = list(post["channel"].values)
    fig, axes = plt.subplots(4, 2, figsize=(10, 8.6), sharex=True, sharey=True)
    rij = []
    for ax, ch in zip(axes.flat, ALL_CH):
        j = chans.index(ch)
        wp = gewichten(a_post.values[:, j])
        wq = gewichten(a_prior.values[:, j])
        lags = np.arange(LAGS)
        mid = np.median(wp, 0)[:LAGS]
        lo, hi = np.percentile(wp, 5, 0)[:LAGS], np.percentile(wp, 95, 0)[:LAGS]
        ax.bar(lags, mid, color=GREEN, width=0.72, label="na de data (mediaan)")
        ax.errorbar(lags, mid, yerr=[mid - lo, hi - mid], fmt="none", ecolor=INK, elinewidth=0.8, capsize=2,
                    label="90%-band")
        ax.plot(lags, np.median(wq, 0)[:LAGS], color=MUTED, ls="--", lw=1.2, marker="o", ms=3,
                label="aanname vooraf (mediaan)")
        am = float(a_post.values[:, j].mean())
        a5, a95 = np.percentile(a_post.values[:, j], [5, 95])
        half = math.log(0.5) / math.log(am) if am > 0 else 0
        ax.set_title(f"{NAMEN[ch]}: α {nl(am, 2)} [{nl(a5, 2)}–{nl(a95, 2)}]")
        ax.text(0.98, 0.9, f"halfwaardetijd ~{nl(half, 1)} wk", transform=ax.transAxes, ha="right", fontsize=8.5,
                color=MUTED)
        aq = a_prior.values[:, j]
        contraction = 1 - a_post.values[:, j].std() / aq.std()
        rij.append((NAMEN[ch], float(np.median(aq)), am, a5, a95, half, contraction))
    for ax in axes[-1]:
        ax.set_xlabel("weken na de besteding")
    for ax in axes[:, 0]:
        ax.set_ylabel("deel van het effect")
    axes[0, 0].legend(loc="upper right", bbox_to_anchor=(1, 0.82), fontsize=7.5)
    fig.tight_layout()
    return save(fig, "05_adstock"), rij


def fig_verzadiging(res):
    curves = res["curves"]
    m = np.array(curves["multipliers"])
    fig, axes = plt.subplots(4, 2, figsize=(10, 8.6))
    rij = []
    for ax, ch in zip(axes.flat, PAID):
        c = curves["channels"][ch]
        spend = np.array(c["spend"], float) / 3 / 1000  # k€ per jaar
        mean, lo, hi = (np.array(c[k]) / 3 for k in ("mean", "p05", "p95"))
        nu = spend[list(m).index(1.0)]
        ax.axvspan(spend[list(m).index(1.5)], spend.max(), color=GREY_LIGHT, lw=0)
        ax.fill_between(spend, lo, hi, color=GREEN, alpha=0.2, lw=0)
        ax.plot(spend, mean, color=GREEN_TEXT, lw=1.8)
        ax.axvline(nu, color=INK, lw=1, ls="--")
        y_nu = mean[list(m).index(1.0)]
        ax.text(0.02, 0.93, f"huidige besteding: € {nl(nu)}k per jaar", transform=ax.transAxes, fontsize=8,
                color=INK, va="top")
        ax.text(0.99, 0.04, "buiten gemeten bereik", transform=ax.transAxes, ha="right", fontsize=7.5, color=MUTED)
        ax.set_title(NAMEN[ch])
        ax.set_ylim(0, None)
        ax.set_xlim(0, None)
        rij.append((NAMEN[ch], nu, y_nu))
    ax = axes.flat[-1]
    ax.axis("off")
    ax.text(0, 0.95, "Hoe lees je dit?", fontsize=10, weight="semibold", va="top")
    ax.text(0, 0.05, "x: uitgaven per jaar (k€), y: leads per jaar door dit kanaal.\n"
            "Lijn = gemiddelde, groen vlak = 90%-band.\nStippellijn = huidige besteding.\n"
            "Grijs = meer dan 1,5× ooit besteed: daar\nrekent het model buiten wat het zag.", fontsize=9,
            color=MUTED, va="bottom", linespacing=1.5)
    for a in axes[-1]:
        a.set_xlabel("uitgaven per jaar (k€)")
    for a in axes[:, 0]:
        a.set_ylabel("leads per jaar")
    fig.tight_layout()
    return save(fig, "06_verzadiging"), rij


def fig_cpl(res):
    rows = []
    for ch in PAID:
        e = res["channel_summary"][ch]
        rows.append((NAMEN[ch], 1 / e["roas"]["mean"], 1 / e["roas"]["p95"], 1 / e["roas"]["p05"],
                     1 / e["mroas"]["mean"]))
    rows.sort(key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(10, 3.6))
    for i, (naam, mid, lo, hi, marg) in enumerate(rows):
        ax.plot([lo, hi], [i, i], color=GREEN if hi < 100 else GREY, lw=5, solid_capstyle="round")
        ax.plot(mid, i, "o", color=INK, ms=7, zorder=3)
        ax.plot(marg, i, "D", color=ORANGE, ms=6, zorder=3, markeredgecolor="white")
        ax.text(1.01, i, f"€ {nl(mid)}  [€ {nl(lo)} – € {nl(hi)}]", transform=ax.get_yaxis_transform(),
                va="center", fontsize=8.5)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(10, 20000)
    ax.set_xticks([10, 30, 100, 300, 1000, 3000, 10000], ["€ 10", "€ 30", "€ 100", "€ 300", "€ 1.000",
                                                          "€ 3.000", "€ 10.000"])
    ax.set_xlabel("kosten per lead (logaritmische schaal)")
    ax.plot([], [], "o", color=INK, label="gemiddelde kosten per lead")
    ax.plot([], [], "D", color=ORANGE, label="kosten per extra lead (bij +10%)")
    ax.plot([], [], color=GREY, lw=5, label="90%-band")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=8.5)
    ax.grid(axis="y", visible=False)
    return save(fig, "07_kosten_per_lead"), rows


def fig_prior_posterior(post, prior):
    chans = list(post["channel"].values)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, var, titel in [(axes[0], "adstock_alpha", "Doorwerking (adstock α)"),
                           (axes[1], "saturation_lam", "Verzadiging (saturation λ)")]:
        for i, ch in enumerate(ALL_CH):
            j = chans.index(ch)
            q = prior[var].values[..., j].ravel()
            p = post[var].values[..., j].ravel()
            for vals, off, kleur, lbl in [(q, -0.17, GREY, "aanname vooraf"), (p, 0.17, GREEN_TEXT, "na de data")]:
                lo, hi = np.percentile(vals, [5, 95])
                ax.plot([lo, hi], [i + off, i + off], color=kleur, lw=4, solid_capstyle="round",
                        label=lbl if i == 0 else None)
                ax.plot(np.median(vals), i + off, "o", color=INK if kleur != GREY else MUTED, ms=4)
        ax.set_title(titel)
        ax.set_yticks(range(len(ALL_CH)), [NAMEN[c] for c in ALL_CH])
        ax.grid(axis="y", visible=False)
    axes[0].invert_yaxis()
    axes[0].legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    return save(fig, "08_prior_posterior")


def fig_cv(res):
    fig, ax = plt.subplots(figsize=(10, 3.6))
    s = res["series"]
    dates = pd.to_datetime(s["dates"])
    ax.plot(dates, s["actual"], color=INK, lw=1.1, label="Werkelijk")
    kleuren = [GREEN_TEXT, PURPLE, ORANGE, BLUE]
    mapes = []
    for k in range(1, 5):
        r = json.loads((WS / "runs" / f"{CV_ID}_fold{k}" / "results.json").read_text())
        rs = r["series"]
        d = pd.to_datetime(rs["dates"])
        h = np.array(rs["holdout"])
        ax.fill_between(d[h], np.array(rs["expected_p05"])[h], np.array(rs["expected_p95"])[h],
                        color=kleuren[k - 1], alpha=0.18, lw=0)
        ax.plot(d[h], np.array(rs["expected_mean"])[h], color=kleuren[k - 1], lw=1.8,
                label=f"Fold {k}: voorspeld zonder deze weken te kennen")
        mapes.append(r["fit"]["mape_holdout"])
        ax.annotate(f"fout {nl(r['fit']['mape_holdout'] * 100, 1)}%", (d[h][6], 1560),
                    ha="center", fontsize=8.5, color=INK)
    ax.set_xlim(pd.Timestamp("2024-07-01"), dates[-1] + pd.Timedelta(days=7))
    ax.set_ylim(700, 1700)
    ax.set_ylabel("leads per week")
    datums(ax)
    ax.legend(loc="lower left", fontsize=7.5, ncol=2)
    return save(fig, "09_cv_voorspelling"), mapes


def fig_cv_varianten():
    fig, ax = plt.subplots(figsize=(10, 2.8))
    kleuren = [GREY, GREEN, BLUE]
    breedte = 0.26
    for i, (naam, cid) in enumerate(CV_VARIANTS.items()):
        d = json.loads((WS / "cv" / cid / "cv_summary.json").read_text())
        mapes = [f["mape_holdout"] * 100 for f in d["folds"]]
        x = np.arange(len(mapes)) + (i - 1) * breedte
        ax.bar(x, mapes, width=breedte - 0.03, color=kleuren[i], label=f"{naam}: gem. {nl(np.mean(mapes), 1)}%")
        for xi, v in zip(x, mapes):
            ax.text(xi, v + 0.2, nl(v, 1), ha="center", fontsize=7.5)
    ax.set_xticks(range(4), ["Fold 1\nQ1 2025", "Fold 2\nQ2 2025", "Fold 3\nQ3 2025", "Fold 4\nQ4 2025"])
    ax.set_ylabel("fout per week (MAPE, %)")
    ax.legend(loc="upper left", fontsize=8.5)
    ax.grid(axis="x", visible=False)
    return save(fig, "10_cv_varianten")


def fig_residuen(res, dates):
    """Residuen over de tijd: agent-mmm noemt dit de nuttigste controle (patroon = iets mist)."""
    s = res["series"]
    r = np.array(s["actual"]) - np.array(s["expected_mean"])
    gl = pd.Series(r).rolling(8, center=True, min_periods=4).mean().values
    fig, ax = plt.subplots(figsize=(10, 2.9))
    ax.axhline(0, color=AXIS, lw=0.8)
    ax.bar(dates, r, width=5, color=np.where(r >= 0, GREEN, GREY), lw=0)
    ax.plot(dates, gl, color=INK, lw=1.6, label="Gemiddelde over 8 weken")
    miss = pd.Timestamp("2025-06-02")
    ax.axvline(miss, color=ORANGE, lw=1, ls="--")
    ax.set_ylabel("werkelijk − model (leads)")
    datums(ax)
    ax.legend(loc="upper left", fontsize=8.5)
    return save(fig, "01b_residuen"), r


def fig_aandeel(res):
    """Aandeel in de leads met 90%-interval, inclusief basislijn (agent-mmm png_share)."""
    cs = res["channel_summary"]
    rijen = [("Basislijn", res["baseline_share"], GREY)]
    rijen += sorted([(NAMEN[ch], cs[ch]["share"], GREEN) for ch in ALL_CH], key=lambda x: -x[1]["mean"])
    fig, ax = plt.subplots(figsize=(10, 3.6))
    for i, (naam, sh, kl) in enumerate(rijen):
        ax.barh(i, sh["mean"] * 100, color=kl, height=0.6)
        ax.plot([sh["p05"] * 100, sh["p95"] * 100], [i, i], color=INK, lw=1.2)
        ax.text(sh["p95"] * 100 + 0.8, i, f"{nl(sh['mean'] * 100, 1)}%  ({nl(sh['p05'] * 100, 1)}–{nl(sh['p95'] * 100, 1)})",
                va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(rijen)), [r[0] for r in rijen])
    ax.invert_yaxis()
    ax.set_xlim(0, 95)
    ax.set_xlabel("aandeel in alle leads 2023–2025 (%)")
    ax.grid(axis="y", visible=False)
    return save(fig, "02b_aandeel")


def fig_scatter(post, scale, fit):
    """Wekelijkse besteding tegen wekelijkse bijdrage: laat zien waar de data ophoudt."""
    cc = post["channel_contribution"].mean(("chain", "draw")) * scale
    fig, axes = plt.subplots(2, 4, figsize=(10, 4.8))
    for ax, ch in zip(axes.ravel(), PAID):
        x = fit[ch].values
        y = cc.sel(channel=ch).values
        ax.scatter(x / 1000, y, s=9, color=GREEN, alpha=0.7, lw=0)
        ax.axvline(x.max() / 1000, color=ORANGE, lw=1, ls="--")
        ax.set_title(NAMEN[ch], fontsize=9.5)
        ax.tick_params(labelsize=7.5)
        ax.set_ylim(bottom=0)
        ax.set_xlim(left=0)
    axes.ravel()[-1].axis("off")
    axes.ravel()[-1].text(0, 0.5, "x = besteding per week (× € 1.000)\ny = bijdrage in leads per week\n"
                          "oranje = hoogste weekbesteding ooit:\nrechts daarvan heeft het model\ngeen data gezien",
                          fontsize=8.5, color=MUTED, va="center")
    fig.tight_layout()
    return save(fig, "06b_scatter")


def kansen(post, scale, fit):
    """Kansuitspraken per kanaal uit de trekkingen: kosten per lead = besteding / bijdrage."""
    cc = post["channel_contribution"].sum("date") * scale
    cpl = {ch: fit[ch].sum() / cc.sel(channel=ch).values.ravel() for ch in PAID}
    rijen = []
    for ch in PAID:
        c = cpl[ch]
        goedkoper = "–" if ch == "occasionplatforms" else f"{nl((c < cpl['occasionplatforms']).mean() * 100)}%"
        rijen.append([NAMEN[ch]] + [f"{nl((c < t).mean() * 100)}%" for t in (50, 100, 250)] + [goedkoper])
    return rijen


def fig_cv_stabiliteit(res):
    """Kosten per lead per fold: blijft de schatting staan als er data bijkomt?"""
    d = json.loads((WS / "cv" / CV_ID / "cv_summary.json").read_text())
    cs = res["channel_summary"]
    fig, axes = plt.subplots(1, 7, figsize=(10, 3.0), sharey=True, sharex=True)
    for ax, ch in zip(axes, PAID):
        pts = [(f"F{f['fold']}", f["roas"][ch]) for f in d["folds"]] + [("Eind", cs[ch]["roas"])]
        for i, (lab, r) in enumerate(pts):
            kl = GREEN_TEXT if lab == "Eind" else INK
            ax.plot([1 / r["p95"], 1 / r["p05"]], [i, i], color=kl, lw=1.2)
            ax.plot(1 / r["mean"], i, "o", color=kl, ms=4)
        ax.set_xscale("log")
        ax.set_title(NAMEN[ch], fontsize=8.5)
        ax.tick_params(labelsize=7)
        ax.set_yticks(range(len(pts)), [p[0] for p in pts])
        ax.set_xlim(10, 20000)
        ax.set_xticks([10, 100, 1000, 10000], ["10", "100", "1k", "10k"])
        ax.xaxis.set_minor_formatter(plt.NullFormatter())
    axes[0].invert_yaxis()
    fig.supxlabel("kosten per lead (€, log-schaal)", fontsize=8.5, color=MUTED)
    fig.tight_layout()
    return save(fig, "10b_cv_stabiliteit")


def diagnostiek(dt):
    import arviz as az
    post = dt["posterior"].to_dataset()
    vars_ = ["adstock_alpha", "saturation_lam", "saturation_beta", "gamma_control", "gamma_fourier",
             "intercept_contribution", "y_sigma"]
    s = az.summary(dt, var_names=vars_, kind="all")
    div = int(dt["sample_stats"]["diverging"].sum())
    return {"divergenties": div, "rhat": float(s["r_hat"].max()), "ess_bulk": float(s["ess_bulk"].min()),
            "ess_tail": float(s["ess_tail"].min()), "mcse": float((s["mcse_mean"] / s["sd"]).max()),
            "chains": int(post.sizes["chain"]), "draws": int(post.sizes["draw"])}


# ---------------------------------------------------------------- html

CSS = """
@page { size: A4; margin: 16mm 15mm 18mm; }
body { font-family: Inter, Arial, sans-serif; color: #000; font-size: 10.5pt; line-height: 1.5; }
h1 { font-size: 26pt; line-height: 1.1; font-weight: 600; letter-spacing: -0.02em; margin: 0 0 8pt; }
h2 { font-size: 16pt; font-weight: 600; letter-spacing: -0.01em; margin: 22pt 0 6pt; break-after: avoid; }
h3 { font-size: 11.5pt; font-weight: 600; margin: 12pt 0 4pt; break-after: avoid; }
p { margin: 0 0 7pt; }
.eyebrow { color: #008941; font-weight: 600; font-size: 9pt; letter-spacing: .08em; text-transform: uppercase; margin-bottom: 6pt; }
.muted { color: #6a7785; }
.lede { font-size: 12pt; color: #3d4752; }
.box { background: #f1f3f5; border-radius: 10pt; padding: 10pt 14pt; margin: 8pt 0 12pt; }
.box.green { background: #dffde4; }
.box.warn { background: #ffefdd; }
figure { margin: 8pt 0 14pt; break-inside: avoid; }
figure img { width: 100%; }
figcaption { font-size: 9pt; color: #6a7785; margin-top: 3pt; }
table { border-collapse: collapse; width: 100%; font-size: 9.5pt; margin: 6pt 0 12pt; break-inside: avoid; }
th { text-align: left; color: #6a7785; font-weight: 600; border-bottom: 1px solid #00000024; padding: 4pt 6pt; }
td { border-bottom: 1px solid #00000014; padding: 4pt 6pt; vertical-align: top; }
td.r, th.r { text-align: right; font-variant-numeric: tabular-nums; }
.page { break-before: page; }
ul { margin: 0 0 8pt; padding-left: 16pt; } li { margin-bottom: 3pt; }
code { font-size: 9pt; background: #f1f3f5; padding: 0 3pt; border-radius: 3pt; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: space-between; }
"""


def tabel(kop, rijen, rechts=()):
    h = "".join(f'<th class="{"r" if i in rechts else ""}">{k}</th>' for i, k in enumerate(kop))
    body = "".join("<tr>" + "".join(f'<td class="{"r" if i in rechts else ""}">{c}</td>' for i, c in enumerate(r))
                   + "</tr>" for r in rijen)
    return f"<table><tr>{h}</tr>{body}</table>"


def fig_html(src, cap):
    return f'<figure><img src="{src}"><figcaption>{cap}</figcaption></figure>'


def main() -> int:
    stijl()
    FIG.mkdir(parents=True, exist_ok=True)
    res, dt, scale, post, prior, fit, dates = laad()
    d = diagnostiek(dt)
    f_fit = fig_fit(res, dates)
    f_dec = fig_decompositie(res, dt, scale, post, dates)
    f_bas = fig_basislijn(dt, scale, post, dates)
    f_kan = fig_kanalen_tijd(res, fit, dates)
    f_ads, ads_rij = fig_adstock(post, prior)
    f_sat, _ = fig_verzadiging(res)
    f_cpl, cpl_rij = fig_cpl(res)
    f_pp = fig_prior_posterior(post, prior)
    f_cv, _ = fig_cv(res)
    f_cvv = fig_cv_varianten()
    f_res, resid = fig_residuen(res, dates)
    f_aan = fig_aandeel(res)
    f_sca = fig_scatter(post, scale, fit)
    kans_rijen = kansen(post, scale, fit)
    f_cvs = fig_cv_stabiliteit(res)
    sampler = json.loads((WS / "runs" / RUN / "metrics.json").read_text()).get("sampler_config", {})

    actual = np.array(res["series"]["actual"])
    exp = np.array(res["series"]["expected_mean"])
    r2 = 1 - ((actual - exp) ** 2).sum() / ((actual - actual.mean()) ** 2).sum()
    mae = np.abs(actual - exp).mean()
    bs = res["baseline_share"]
    cs = res["channel_summary"]

    kanaal_rijen = []
    for ch in PAID:
        e = cs[ch]
        c = e["contribution"]
        kanaal_rijen.append([NAMEN[ch], f"€ {nl(e['spend'] / 3)}",
                             f"{nl(c['mean'] / 3)} ({nl(c['p05'] / 3)} – {nl(c['p95'] / 3)})",
                             f"€ {nl(1 / e['roas']['mean'])} (€ {nl(1 / e['roas']['p95'])} – € {nl(1 / e['roas']['p05'])})",
                             f"€ {nl(1 / e['mroas']['mean'])}"])
    nb = cs["nieuwsbrief_verzonden"]["contribution"]
    kanaal_rijen.append(["Nieuwsbrief", "–", f"{nl(nb['mean'] / 3)} ({nl(nb['p05'] / 3)} – {nl(nb['p95'] / 3)})",
                         "–", "–"])

    ads_tabel = tabel(["Kanaal", "α vooraf (mediaan)", "α na de data [90%]", "Halfwaardetijd", "Contraction"],
                      [[n, nl(q, 2), f"{nl(m, 2)} [{nl(a, 2)}–{nl(b, 2)}]", f"{nl(h, 1)} wk", nl(c, 2)]
                       for n, q, m, a, b, h, c in ads_rij], rechts=(1, 2, 3, 4))

    html = f"""<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8"><title>MMM Van den Udenhout – data-analisten</title>
<style>{CSS}</style></head><body>

<section class="cover">
<div>
<p class="eyebrow">Marketing mix model · verantwoording voor data-analisten</p>
<h1>Van den Udenhout: hoe het model werkt, wat het vond en hoe betrouwbaar dat is</h1>
<p class="lede">Grafieken uit het eindmodel <code>{RUN}</code>: de opbouw van de leads over de tijd, doorwerking (adstock),
verzadiging, kosten per lead, de voorspeltoets en de rekencontroles.</p>
</div>
<div class="box warn"><b>Fictieve proefdata.</b> Dit rapport laat de werkwijze zien. Het zijn geen echte cijfers van
Van den Udenhout.</div>
<div>
<p class="muted">6 december 2026 · pymc-marketing 1.5.0 · PyMC 6.4.0 · ArviZ 1.3.0 · random seed 42<br>
Begrippen: <code>docs/begrippen.md</code> · Advies voor de CMO: <code>rapport_cmo.md</code> en de presentatie</p>
</div>
</section>

<h2 class="page">Conclusie vooraf</h2>
<ul>
<li><b>Het model is goed genoeg voor een voorzichtige budgetverschuiving (±25% per kanaal), nog niet voor grotere stappen.</b></li>
<li><b>Het rekenwerk is in orde.</b> Weken die het model niet kende, voorspelt het met gemiddeld ~5% fout.</li>
<li><b>De zwakke plek zit in de data, niet in het rekenwerk.</b> Hoe lang een kanaal doorwerkt (adstock) en hoe snel het
verzadigt (saturation) kon het model niet leren: daar staan onze aannames vooraf. Radio, buitenreclame en YouTube
varieerden te weinig om hun effect scherp te bepalen.</li>
<li><b>Er is geen experiment gedaan.</b> Het model ziet samenhang in de tijd, geen bewezen oorzaak.</li>
</ul>

<h2>1. Past het model bij de werkelijkheid?</h2>
<p>Ja. Het gemiddelde model volgt de werkelijke leads per week goed: het verklaart {nl(r2 * 100)}% van de schommelingen
(R², het deel van de variatie dat het model verklaart) en zit er gemiddeld {nl(mae)} leads per week naast.</p>
{fig_html(f_fit, "Werkelijke leads per week (zwart) tegen het model (groen), met de 90%-band van het model. De band is "
          "breed omdat hij ook de toevallige schommeling per week bevat.")}
<p class="muted">agent-mmm noemt een R² van 0,375. Dat getal is per gesimuleerde reeks berekend, inclusief de
toevallige ruis per week, en is daardoor stelselmatig lager. Het is niet te vergelijken met een gewone R².</p>
<h3>Waar zit het model naast? Residuen over de tijd</h3>
<p>Een <b>residu</b> is werkelijk min model, per week. Volgens agent-mmm is dit de nuttigste controle: losse uitschieters
zijn normaal, maar een <b>patroon</b> (maandenlang te hoog, of elk jaar in dezelfde periode) wijst op iets dat het model mist,
zoals een actie of een prijsverandering. De zwarte lijn moet rond nul blijven.</p>
{fig_html(f_res, "Residu per week (groen = werkelijk hoger dan het model, grijs = lager) met het gemiddelde over 8 weken. "
          f"Grootste afwijking: {nl(np.abs(resid).max())} leads. Oranje stippellijn = de ingevulde leadweek.")}
<p>Wat valt op? In de eerste weken van 2023 zit het model te laag: het kent de doorwerking van media van vóór 2023 niet
(dat is normaal bij het begin van een reeks). In het najaar van 2024 en rond augustus 2025 ligt de lijn een paar
maanden aan één kant van nul. Dat kan een actie of marktbeweging zijn die niet in het model zit; de leaseprijs, die in
het eindmodel ontbreekt, is een kandidaat. Verder blijft de lijn rond nul, dus het model mist geen groot structureel patroon.</p>

<h2 class="page">2. Waar komen de leads vandaan? Basislijn en kanalen over de tijd</h2>
<p><b>Ongeveer twee derde van de leads komt er hoe dan ook.</b> De basislijn (alles behalve media) is
{nl(bs['mean'] * 100)}%; we zijn 90% zeker dat die tussen {nl(bs['p05'] * 100)}% en {nl(bs['p95'] * 100)}% ligt. De rest
komt van media en nieuwsbrief, vooral occasionplatforms en Google Search.</p>
{fig_html(f_dec, "Opbouw van de leads per week: basislijn (grijs) met daarop de bijdrage per kanaalgroep. Zwarte lijn = "
          "werkelijk. Percentages rechts = aandeel over 2023–2025. Gemiddelde van het model.")}
<h3>Waaruit bestaat de basislijn?</h3>
<p>De basislijn is opgebouwd uit vaste onderdelen. Elk paneel toont één onderdeel in leads per week, met een eigen
schaal. Let op de schaal: het startniveau is veruit het grootste deel.</p>
{fig_html(f_bas, "Onderdelen van de basislijn. Het startniveau is vast; trend, seizoen en de stuurvariabelen bewegen "
          "eromheen. De seizoensgolf telt over een jaar op tot ongeveer nul.")}
<h3>Aandeel per bron, met onzekerheid</h3>
<p>Hetzelfde verhaal als één getal per bron, maar nu mét 90%-band. Let op het verschil tussen <b>grootte</b> en
<b>rendement</b>: een groot aandeel zegt niet dat een kanaal goedkoop is (dat staat in paragraaf 6).</p>
{fig_html(f_aan, "Aandeel in alle leads 2023–2025: balk = gemiddelde, zwarte lijn = 90%-band. De basislijn en de "
          "media lenen van elkaar: is de basislijn hoger, dan zijn de kanalen samen kleiner.")}

<h2 class="page">3. Wat doet elk kanaal over de tijd?</h2>
<p>Per kanaal de geschatte bijdrage in leads per week (groene lijn). Grijs gearceerd zijn de weken waarin het kanaal
actief was. Bij radio, buitenreclame en YouTube zie je de blokken: het effect gaat na een blok nog een paar weken door
(adstock) en is in absolute aantallen klein.</p>
{fig_html(f_kan, "Bijdrage per kanaal per week (gemiddelde van het model). Titel = leads per jaar, gemiddeld 2023–2025. "
          "Elk paneel heeft een eigen schaal.")}

<h2 class="page">4. Doorwerking: adstock</h2>
<p><b>Adstock</b> beschrijft hoe lang het effect van een besteding naijlt. We gebruiken geometrische adstock: elke week
houdt het effect een vast deel α over van de week ervoor. Bij α = 0,5 is het effect na 1 week gehalveerd. De
<b>halfwaardetijd</b> is het aantal weken tot de helft van het effect over is.</p>
{fig_html(f_ads, "Per kanaal: welk deel van het totale effect in elke week na de besteding valt (groen, met 90%-band). "
          "Stippellijn = wat we vooraf aannamen. Liggen die dicht bij elkaar, dan heeft de data weinig toegevoegd.")}
{ads_tabel}
<div class="box"><b>Hoe lees je dit?</b> De contraction zegt hoeveel smaller de onzekerheid is geworden ten opzichte van de
aanname vooraf (0 = niets geleerd, 1 = alles uit de data). Onder 0,2 is de doorwerking vooral onze aanname, geen bevinding.
Bij de meeste kanalen is dat zo: de data had te weinig variatie om de doorwerking los te zien van het directe effect.</div>

<h2 class="page">5. Verzadiging: wat levert extra budget op?</h2>
<p><b>Verzadiging</b> (saturation) betekent dat elke extra euro minder oplevert dan de vorige. De curves tonen per kanaal
hoeveel leads per jaar het kanaal oplevert bij een andere besteding, terwijl de andere kanalen gelijk blijven.</p>
{fig_html(f_sat, "Responscurves per kanaal: leads per jaar (y) bij uitgaven per jaar (x). Stippellijn = huidige "
          "besteding; grijs = meer dan 1,5× ooit besteed, daar rekent het model buiten wat het zag.")}
<p>Een vlakke curve rond de huidige besteding betekent dat extra geld weinig oplevert; een steile curve dat er nog ruimte
is. Omdat de vorm van de curve grotendeels uit de aanname vooraf komt (paragraaf 7), is de helling onzekerder dan het
niveau.</p>
<h3>Wat heeft het model echt gezien?</h3>
<p>De curves hierboven zijn doorgetrokken. Hieronder elke week als punt: wat er werd uitgegeven en wat het model als
bijdrage toekent. Waar de punten ophouden, houdt de kennis van het model op. Een kanaal met weinig verschillende
bestedingen (bijvoorbeeld altijd aan of altijd uit) geeft weinig informatie over de vorm van de curve.</p>
{fig_html(f_sca, "Besteding per week tegen bijdrage per week (gemiddelde van het model). De punten liggen op één lijn "
          "omdat de bijdrage een vaste functie van de besteding is, met doorwerking uit eerdere weken als spreiding.")}

<h2 class="page">6. Kosten per lead per kanaal</h2>
<p>Het model rekent in leads per euro. Kosten per lead (CPL) is 1 gedeeld door dat getal, dus de onder- en bovenkant van
de band wisselen van plaats. <b>Kosten per extra lead</b> is de prijs van een lead bij 10% meer uitgaven.</p>
{fig_html(f_cpl, "Kosten per lead per kanaal met de 90%-band (logaritmische schaal). Zwart = gemiddelde kosten per lead, "
          "oranje = kosten per extra lead. Groene band = valt helemaal onder € 100.")}
{tabel(["Kanaal", "Uitgaven/jaar", "Leads/jaar (90%-band)", "Kosten per lead (90%-band)", "Per extra lead"],
       kanaal_rijen, rechts=(1, 2, 3, 4))}
<h3>Hoe zeker is het? In kansen</h3>
<p>Een band is lastig te gebruiken voor een besluit. Daarom ook als kans, rechtstreeks uit de {nl(d['chains'] * d['draws'])}
trekkingen van het model: in welk deel van de trekkingen zijn de kosten per lead lager dan een drempel?</p>
{tabel(["Kanaal", "P(CPL < € 50)", "P(CPL < € 100)", "P(CPL < € 250)", "P(goedkoper dan occasionplatforms)"],
       kans_rijen, rechts=(1, 2, 3, 4))}
<p>Alleen bij de occasionplatforms is de band smal genoeg om stellig te zijn. Bij Google Search loopt hij van zeer
goedkoop tot matig. Bij radio, buitenreclame en YouTube is hij zeer breed.</p>

<h2 class="page">7. Wat heeft het model van de data geleerd?</h2>
<p>Per kanaal de aanname vooraf (grijs) naast de schatting na de data (groen), elk met de 90%-band. Liggen ze bijna op
elkaar, dan bepaalt onze aanname de uitkomst en niet de data.</p>
{fig_html(f_pp, "Aanname vooraf tegen schatting na de data, voor doorwerking (α) en verzadiging (λ). Punt = mediaan, "
          "lijn = 90%-band.")}
<p><b>Conclusie:</b> de grootte van het media-effect komt deels uit de data, de vorm (doorwerking en verzadiging) vooral
uit de aannames. De kosten per extra lead en de budgetverschuiving hangen juist van die vorm af. Dat is de reden om voor
een voorzichtige stap (±25%) te kiezen.</p>

<h2 class="page">8. Voorspelt het model weken die het niet kende?</h2>
<p>Met <b>time-slice cross-validation</b> trainen we het model tot een bepaalde week en laten het dan het volgende
kwartaal voorspellen. Dat herhalen we 4 keer (folds), steeds een kwartaal verder.</p>
{fig_html(f_cv, "Werkelijke leads (zwart) en de voorspelling van elke fold voor het kwartaal dat hij niet kende, met "
          "90%-band. 'fout' = gemiddelde afwijking per week (MAPE). De smalle piek in juni 2025 (afgesneden) is de "
          "ontbrekende leadweek: in fold 2 valt die in de testperiode, en het model kent het effect van de aparte "
          "kolom voor die week dan nog niet. Daardoor is de band in die ene week zeer breed.")}
{fig_html(f_cvv, "Fout per testkwartaal voor de drie varianten. Variant B voorspelt gemiddeld het best en is het "
          "eindmodel geworden.")}
<p>We sturen hier op de fout in leads (MAPE) en niet op R²: binnen 13 weken schommelen de leads weinig, dus een paar
procent fout is al groot vergeleken met die spreiding en R² zakt dan onder nul.</p>
<h3>Blijven de kosten per lead staan als er data bijkomt?</h3>
<p>Elke fold is een model op minder data. Springt de schatting per fold heen en weer, dan is hij niet stabiel en hangt hij
van toevallige weken af. Overlappen de banden, dan is er niets wezenlijks veranderd.</p>
{fig_html(f_cvs, "Kosten per lead per kanaal in fold 1–4 (zwart) en in het eindmodel op alle data (groen), met 90%-band. "
          "Logaritmische schaal: elke streep op de as is een factor.")}

<h2 class="page">9. Is het rekenwerk betrouwbaar?</h2>
<p><b>Ja.</b> {d['chains']} losse rekenrondes van elk {nl(d['draws'])} trekkingen komen op hetzelfde uit, nergens vloog
het rekenwerk uit de bocht, en er zijn ruim genoeg bruikbare trekkingen.</p>
{tabel(["Controle (term)", "In gewone taal", "Uitkomst", "Norm"], [
    ["Divergenties", "Vloog het rekenwerk ergens uit de bocht?", str(d['divergenties']), "0"],
    ["R-hat (rank-genormaliseerd)", "Komen de rekenrondes op hetzelfde uit?", f"max {nl(d['rhat'], 3)}", "≤ 1,01"],
    ["ESS bulk", "Genoeg bruikbare trekkingen voor het midden?", f"min {nl(d['ess_bulk'])}", "≥ 400"],
    ["ESS tail", "Genoeg bruikbare trekkingen voor de randen van de band?", f"min {nl(d['ess_tail'])}", "≥ 400"],
    ["MCSE", "Hoeveel verschuiven de getallen door toeval in het rekenwerk?",
     f"max {nl(d['mcse'] * 100, 1)}% van de onzekerheid", "klein"],
], rechts=(2,))}
<p class="muted">Instellingen van de sampler (het rekenprogramma, NUTS): {sampler.get('chains')} rekenrondes,
{nl(sampler.get('tune', 0))} opwarmstappen die worden weggegooid, {nl(sampler.get('draws', 0))} trekkingen per ronde,
target_accept {nl(sampler.get('target_accept', 0), 2)} (hoe voorzichtig de stapgrootte is; hoger = kleinere stappen, minder
kans op uit de bocht vliegen, trager). De CV-folds draaiden met 1.500 opwarmstappen, 1.000 trekkingen en 0,95.</p>

<h2>10. Keuzes en beperkingen</h2>
<h3>Belangrijkste keuzes</h3>
<ul>
<li><b>Uitkomst:</b> alle CRM-leads, landelijk, per week (156 weken, 2023–2025).</li>
<li><b>Google Search merk en generiek samengevoegd</b> (bewogen voor 98% gelijk op); AutoScout24 en Marktplaats samen als occasionplatforms.</li>
<li><b>Websitebezoeken weggelaten</b>: dat is een tussenstap (mediator) tussen media en lead.</li>
<li><b>Nieuwsbrief</b> als kanaal zonder kosten.</li>
<li><b>Leaseprijsindex weggelaten</b> in het eindmodel (variant B), op basis van de voorspeltoets.</li>
<li><b>Ontbrekende leadweek (2–8 juni 2025)</b> ingevuld met het gemiddelde van de buurweken plus een eigen aan/uit-kolom.</li>
<li><b>Stuurvariabelen zelf geschaald</b>: pymc-marketing doet dat niet.</li>
</ul>
<h3>Beperkingen</h3>
<ul>
<li>Geen experiment: andere verdelingen van het krediet passen deze data bijna even goed.</li>
<li>Doorwerking en verzadiging zijn vooral aannames (paragraaf 4, 5 en 7).</li>
<li>Merk- en generiek zoeken zijn samengevoegd; geen apart oordeel over merkzoeken.</li>
<li>De leaseprijs zit niet in het model; het model is landelijk.</li>
<li>Fictieve proefdata.</li>
</ul>
<p class="muted">Opnieuw maken: <code>scripts/prepare_udenhout.py</code> → <code>scripts/priors_udenhout.py</code> →
fit (<code>/mmm-model-doorrekenen</code>) → <code>scripts/cv_time_slice.py</code> → <code>scripts/rapport_pdf_udenhout.py</code>.</p>
</body></html>"""
    (OUT / "rapport_data_analisten.html").write_text(html, encoding="utf-8")

    # PDF via Chromium (Playwright voor Node is voorgeïnstalleerd; niet in de Python-lock).
    import subprocess
    footer = ('<div style="font-family:Inter,Arial;font-size:8px;color:#6a7785;width:100%;text-align:center">'
              'MMM Van den Udenhout · fictieve proefdata · pagina <span class="pageNumber"></span> van '
              '<span class="totalPages"></span></div>')
    js = """
const { chromium } = require('playwright');
(async () => {
  const [html, pdf, footer] = process.argv.slice(1);
  const b = await chromium.launch();
  const page = await b.newPage();
  await page.goto('file://' + html, { waitUntil: 'networkidle' });
  await page.pdf({ path: pdf, format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>', footerTemplate: footer,
    margin: { top: '16mm', bottom: '18mm', left: '15mm', right: '15mm' } });
  await b.close();
})();
"""
    subprocess.run(["node", "-e", js, str(OUT / "rapport_data_analisten.html"),
                    str(OUT / "rapport_data_analisten.pdf"), footer], check=True)
    print("PDF:", OUT / "rapport_data_analisten.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
