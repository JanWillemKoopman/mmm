"""Analyse van de twee eindmodellen van Swiss Sense (winkelomzet en online omzet).

Leest mmm-workspace/runs/eind_winkel en eind_online, rekent alles uit wat het rapport
nodig heeft en schrijft het naar docs/swiss-sense/rapport/analyse.json:

* diagnostiek per model (divergenties, rank R-hat, bulk/tail ESS, MCSE, BFMI)
* fit (R2, MAPE) en de weekreeks werkelijk vs model met 90%-band
* bijdrage en ROAS per kanaal: winkel, online en totaal, met 90%-intervallen
* deel van het effect dat in de winkel landt
* decompositie per week (basis, offline media, online activiteiten)
* uitwerking (halfwaardetijd) en verzadiging, responscurves, marginale ROAS
* budgetscenario's met een vangrailladder op het totale effect (winkel + online)
* platform-ROAS tegenover MMM-ROAS
* controlevariabelen en priors tegenover posteriors

Het model zelf wordt niet opnieuw gefit. De responscurves en budgetscenario's rekenen
met de posterior-trekkingen van adstock (geometrisch, genormaliseerd) en logistische
verzadiging; scripts controleert eerst dat die formule de channel_contribution van het
model exact reproduceert.

Gebruik: .venv-mmm/bin/python scripts/analyse_swiss_sense.py
"""
from __future__ import annotations

import json
import os
import warnings
from pathlib import Path

import arviz as az
import numpy as np
import pandas as pd
from scipy.optimize import minimize

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "mmm-workspace" / "runs"
OUT = ROOT / "docs" / "swiss-sense" / "rapport"
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(20261217)
RUN_W = os.environ.get("RUN_W", "eind3_winkel")    # eindmodellen (spec_v3)
RUN_O = os.environ.get("RUN_O", "eind3b_online")
N_DRAWS = 1000          # trekkingen per model voor de nabewerking
Q = (0.05, 0.95)        # 90%-interval

LABEL = {
    "tv": "Tv", "radio": "Radio", "online_video": "Online video", "meta": "Meta (Facebook, Instagram)",
    "tiktok": "TikTok", "search_brand": "Google zoeken merknaam", "search_generic": "Google zoeken algemeen",
    "shopping_pmax": "Google Shopping en PMax", "display": "Display", "affiliate": "Affiliate",
    "folders": "Folders", "pr_influencers": "PR en influencers", "kameo_media": "Kameo Sleep-campagnes",
    "email_sends": "E-mail",
}
OFFLINE = {"tv", "radio", "folders"}
GELD_KANALEN_UIT_MODEL = ["search_brand", "affiliate"]   # wel besteding, niet als oorzaak in het model


def q(x):
    x = np.asarray(x)
    return {"gem": float(x.mean()), "med": float(np.median(x)),
            "p05": float(np.quantile(x, Q[0])), "p95": float(np.quantile(x, Q[1]))}


def thin(arr: np.ndarray, n: int) -> np.ndarray:
    """arr heeft de trekkingen op as 0; neem n gelijk verdeelde trekkingen."""
    idx = np.linspace(0, arr.shape[0] - 1, n).astype(int)
    return arr[idx]


def stack(da):
    return da.stack(sample=("chain", "draw")).transpose("sample", ...).values


def adstock(x: np.ndarray, alpha: np.ndarray, l_max: int) -> np.ndarray:
    """x: (T,), alpha: (S,) -> (S, T), genormaliseerd zoals pymc-marketing."""
    w = alpha[:, None] ** np.arange(l_max)[None, :]
    w = w / w.sum(1, keepdims=True)
    T = len(x)
    out = np.zeros((len(alpha), T))
    for lag in range(l_max):
        out[:, lag:] += w[:, [lag]] * x[None, : T - lag]
    return out


class Model:
    def __init__(self, run_id: str):
        self.run_id = run_id
        self.dt = az.from_netcdf(RUNS / run_id / "model.nc")
        cd, p = self.dt["constant_data"], self.dt["posterior"]
        self.channels = [str(c) for c in p["channel"].values]
        self.controls = [str(c) for c in p["control"].values]
        self.dates = pd.to_datetime(p["date"].values)
        self.ts = float(cd["target_scale"].values)
        self.cs = cd["channel_scale"].values
        self.X = cd["channel_data"].values
        self.y = cd["target_data"].values * (self.ts if cd["target_data"].values.max() < 50 else 1)
        self.alpha = thin(stack(p["adstock_alpha"]), N_DRAWS)
        self.lam = thin(stack(p["saturation_lam"]), N_DRAWS)
        self.beta = thin(stack(p["saturation_beta"]), N_DRAWS)
        self.cc = thin(stack(p["channel_contribution"]), N_DRAWS) * self.ts          # S,T,C
        self.mu = thin(stack(p["mu"]), N_DRAWS) * self.ts
        self.seas = thin(stack(p["yearly_seasonality_contribution"]), N_DRAWS) * self.ts
        self.ctrl = thin(stack(p["control_contribution"]), N_DRAWS) * self.ts       # S,T,K
        icpt = thin(stack(p["intercept_contribution"]), N_DRAWS) * self.ts
        # met een meebewegend basisniveau is het intercept per week verschillend: altijd (S, T)
        self.icpt = icpt if icpt.ndim == 2 else np.repeat(icpt[:, None], len(self.dates), axis=1)
        # seizoen = Fourier-golven + de maandniveaus (controls maand_*); overige controls apart
        self.maand_idx = [j for j, c in enumerate(self.controls) if c.startswith("maand_")]
        self.ctrl_idx = [j for j, c in enumerate(self.controls) if not c.startswith("maand_")]
        self.seas = self.seas + self.ctrl[:, :, self.maand_idx].sum(2)
        self.gamma = thin(stack(p["gamma_control"]), N_DRAWS)
        self.l_max = self._find_lmax()

    def _find_lmax(self) -> int:
        xs = self.X / self.cs
        for L in range(2, 40):
            ok = True
            for i in range(len(self.channels)):
                a = adstock(xs[:, i], self.alpha[:3, i], L)
                m = self.beta[:3, [i]] * np.tanh(self.lam[:3, [i]] * a / 2) * self.ts
                if np.abs(m - self.cc[:3, :, i]).max() > 1e-6 * self.ts:
                    ok = False
                    break
            if ok:
                return L
        raise RuntimeError(f"{self.run_id}: formule reproduceert channel_contribution niet")

    def contribution(self, i: int, x: np.ndarray) -> np.ndarray:
        """Bijdrage per trekking per week bij bestedingsreeks x van kanaal i -> (S, T)."""
        a = adstock(x / self.cs[i], self.alpha[:, i], self.l_max)
        return self.beta[:, [i]] * np.tanh(self.lam[:, [i]] * a / 2) * self.ts

    def steady(self, i: int, weekly: np.ndarray) -> np.ndarray:
        """Bijdrage per week bij een constante weekbesteding (S, len(weekly))."""
        return self.beta[:, [i]] * np.tanh(self.lam[:, [i]] * weekly[None, :] / self.cs[i] / 2) * self.ts

    def diagnostics(self) -> dict:
        dt = self.dt
        names = [v for v in ("saturation_lam", "saturation_beta", "adstock_alpha", "gamma_fourier",
                             "gamma_control", "intercept_baseline", "intercept_latent_process_raw_ls",
                             "intercept_latent_process_raw_eta", "y_sigma")
                 if v in dt["posterior"]]
        s = az.summary(dt, var_names=names, kind="diagnostics")
        ss = dt["sample_stats"]
        energy = ss["energy"].values
        bfmi = [float(np.sum(np.diff(e) ** 2) / np.sum((e - e.mean()) ** 2)) for e in energy]
        tot = dt["posterior"]["channel_contribution"].sum("date") * self.ts
        ess_tot = az.ess(tot.to_dataset(name="t"))["t"].values
        mcse_tot = az.mcse(tot.to_dataset(name="t"))["t"].values
        sd_tot = tot.std(("chain", "draw")).values
        return {
            "chains": int(dt["posterior"].sizes["chain"]), "draws": int(dt["posterior"].sizes["draw"]),
            "divergenties": int(ss["diverging"].sum()),
            "max_rhat": float(s["r_hat"].max()), "max_rhat_par": str(s["r_hat"].idxmax()),
            "min_ess_bulk": float(s["ess_bulk"].min()), "min_ess_tail": float(s["ess_tail"].min()),
            "max_mcse_t_sd_bijdrage": float(np.max(mcse_tot / sd_tot)),
            "min_ess_bijdrage": float(ess_tot.min()),
            "bfmi": bfmi, "max_treedepth": int(ss["tree_depth"].max()) if "tree_depth" in ss else None,
            "l_max": self.l_max,
        }

    def fit(self) -> dict:
        pp = None
        if "posterior_predictive" in self.dt.children:
            grp = self.dt["posterior_predictive"]
            var = "y" if "y" in grp.data_vars else [v for v in grp.data_vars][0]
            pp = thin(stack(grp[var]), N_DRAWS)
            if pp.max() < 50:
                pp = pp * self.ts
        mu_m = self.mu.mean(0)
        y = self.y
        r2 = 1 - np.sum((y - mu_m) ** 2) / np.sum((y - y.mean()) ** 2)
        mape = float(np.mean(np.abs(y - mu_m) / y))
        band = pp if pp is not None else self.mu
        cover = float(np.mean((y >= np.quantile(band, 0.05, 0)) & (y <= np.quantile(band, 0.95, 0))))
        return {"r2": float(r2), "mape": mape, "dekking_90": cover,
                "reeks": {"datum": [d.strftime("%Y-%m-%d") for d in self.dates], "werkelijk": y.tolist(),
                          "model": mu_m.tolist(), "p05": np.quantile(band, 0.05, 0).tolist(),
                          "p95": np.quantile(band, 0.95, 0).tolist()}}


def main() -> None:
    df = pd.read_csv(ROOT / "mmm-workspace" / "data" / "swiss_sense_modeldata.csv", parse_dates=["date"])
    W, O = Model(RUN_W), Model(RUN_O)
    assert W.channels == O.channels and W.l_max == O.l_max
    ch = W.channels
    paid = [c for c in ch if c != "email_sends"]
    perm = RNG.permutation(N_DRAWS)        # onafhankelijke modellen: trekkingen willekeurig koppelen
    res: dict = {"kanalen": ch, "labels": LABEL, "offline": sorted(OFFLINE), "l_max": W.l_max}
    res["diagnostiek"] = {"winkel": W.diagnostics(), "online": O.diagnostics()}
    res["fit"] = {"winkel": W.fit(), "online": O.fit()}

    # ---- bijdrage en ROAS over de hele periode en het laatste jaar ----
    jaren = len(df) / 52.0
    last = slice(len(df) - 52, len(df))
    kan = {}
    for i, c in enumerate(ch):
        sw = W.cc[:, :, i].sum(1)
        so = O.cc[perm, :, i].sum(1)
        spend = float(df[c].sum())
        d = {"label": LABEL[c], "groep": "offline" if c in OFFLINE else "online",
             "besteding_per_jaar": spend / jaren, "besteding_laatste_jaar": float(df[c].iloc[last].sum()),
             "bijdrage_winkel_per_jaar": q(sw / jaren), "bijdrage_online_per_jaar": q(so / jaren),
             "bijdrage_totaal_per_jaar": q((sw + so) / jaren),
             "aandeel_winkel": q(sw / (sw + so))}
        if c != "email_sends":
            d["roas_winkel"] = q(sw / spend)
            d["roas_online"] = q(so / spend)
            d["roas_totaal"] = q((sw + so) / spend)
        a = np.concatenate([W.alpha[:, i], O.alpha[:, i]])
        d["halfwaarde_weken"] = q(np.log(0.5) / np.log(a))
        d["alpha_winkel"] = q(W.alpha[:, i])
        kan[c] = d
    res["kanaal"] = kan

    # ---- online activiteiten samen -> winkel ----
    on_idx = [i for i, c in enumerate(ch) if c not in OFFLINE]
    off_idx = [i for i, c in enumerate(ch) if c in OFFLINE]
    on_w = W.cc[:, :, on_idx].sum((1, 2)) / jaren
    on_o = O.cc[perm][:, :, on_idx].sum((1, 2)) / jaren
    off_w = W.cc[:, :, off_idx].sum((1, 2)) / jaren
    off_o = O.cc[perm][:, :, off_idx].sum((1, 2)) / jaren
    on_spend = sum(df[c].sum() for c in ch if c not in OFFLINE and c != "email_sends") / jaren
    off_spend = sum(df[c].sum() for c in OFFLINE) / jaren
    res["groepen"] = {
        "online": {"besteding_per_jaar": on_spend, "winkel": q(on_w), "online": q(on_o), "totaal": q(on_w + on_o),
                   "aandeel_winkel": q(on_w / (on_w + on_o)),
                   "roas_winkel_excl_email": None},
        "offline": {"besteding_per_jaar": off_spend, "winkel": q(off_w), "online": q(off_o),
                    "totaal": q(off_w + off_o), "aandeel_winkel": q(off_w / (off_w + off_o)),
                    "roas_totaal": q((off_w + off_o) / off_spend)},
    }
    on_paid = [i for i, c in enumerate(ch) if c not in OFFLINE and c != "email_sends"]
    pw = W.cc[:, :, on_paid].sum((1, 2)) / jaren
    po = O.cc[perm][:, :, on_paid].sum((1, 2)) / jaren
    res["groepen"]["online"]["roas_winkel_excl_email"] = q(pw / on_spend)
    res["groepen"]["online"]["roas_online_excl_email"] = q(po / on_spend)
    res["groepen"]["online"]["roas_totaal_excl_email"] = q((pw + po) / on_spend)

    # ---- omzet en mediabudget ----
    res["omzet"] = {
        "winkel_per_jaar": float(df["omzet_winkel"].sum() / jaren),
        "online_per_jaar": float(df["omzet_online"].sum() / jaren),
        "totaal_per_jaar": float(df["omzet"].sum() / jaren),
        "media_per_jaar": float(sum(df[c].sum() for c in paid + GELD_KANALEN_UIT_MODEL) / jaren),
        "media_in_model_per_jaar": float(sum(df[c].sum() for c in paid) / jaren),
        "per_jaar": df.assign(j=df.date.dt.year).groupby("j")[["omzet_winkel", "omzet_online"]].sum()
                      .reset_index().to_dict("records"),
        "besteding_per_jaar_kanaal": df.assign(j=df.date.dt.year).groupby("j")[paid + GELD_KANALEN_UIT_MODEL
                                     + ["email_sends"]].sum().reset_index().to_dict("records"),
    }
    for M, naam in ((W, "winkel"), (O, "online")):
        media = M.cc.sum((1, 2))
        res["omzet"][f"media_aandeel_{naam}"] = q(media / M.y.sum())

    # ---- decompositie per week (gemiddelde over trekkingen) ----
    def decomp(M: Model) -> dict:
        ctrl = M.ctrl[:, :, M.ctrl_idx].mean(0)
        basis = M.icpt.mean(0) + M.seas.mean(0) + ctrl.sum(1)
        off = M.cc[:, :, off_idx].sum(2).mean(0)
        on = M.cc[:, :, on_idx].sum(2).mean(0)
        return {"datum": [d.strftime("%Y-%m-%d") for d in M.dates], "basis": basis.tolist(),
                "offline": off.tolist(), "online": on.tolist(), "werkelijk": M.y.tolist(),
                "intercept": M.icpt.mean(0).tolist(),
                "seizoen": M.seas.mean(0).tolist(),
                "controls": {M.controls[j]: ctrl[:, n].tolist() for n, j in enumerate(M.ctrl_idx)},
                "basis_aandeel": q((M.icpt.sum(1) + M.seas.sum(1)
                                    + M.ctrl[:, :, M.ctrl_idx].sum((1, 2))) / M.y.sum())}
    res["decompositie"] = {"winkel": decomp(W), "online": decomp(O)}

    # ---- controlevariabelen: gemiddeld effect per week per standaardafwijking / per aan-week ----
    res["controls"] = {}
    for M, naam in ((W, "winkel"), (O, "online")):
        res["controls"][naam] = {k: q(M.gamma[:, j] * M.ts) for j, k in enumerate(M.controls)
                                 if not k.startswith("maand_")}
        res.setdefault("maandniveau", {})[naam] = {k[6:]: q(M.gamma[:, j] * M.ts)
                                                   for j, k in enumerate(M.controls) if k.startswith("maand_")}

    # ---- responscurves (constante weekbesteding) en marginale ROAS ----
    curves = {}
    for i, c in enumerate(paid):
        j = ch.index(c)
        cur = float(df[c].iloc[last].mean())
        grid = np.linspace(0, max(cur * 2.5, df[c].max() * 0.8), 60)
        sw, so = W.steady(j, grid), O.steady(j, grid)[perm]
        tot = sw + so
        curves[c] = {"week_besteding": grid.tolist(), "huidig": cur,
                     "totaal_gem": tot.mean(0).tolist(), "totaal_p05": np.quantile(tot, .05, 0).tolist(),
                     "totaal_p95": np.quantile(tot, .95, 0).tolist(), "winkel_gem": sw.mean(0).tolist()}
    res["curves"] = curves

    # ---- budget: elk kanaal schaalt zijn eigen weekpatroon met een factor m ----
    hist = {c: df[c].to_numpy(float) for c in ch}
    spend52 = {c: float(df[c].iloc[last].sum()) for c in paid}

    def contrib52(c: str, m: float) -> np.ndarray:
        j = ch.index(c)
        x = hist[c] * m
        return W.contribution(j, x)[:, last].sum(1) + O.contribution(j, x)[perm][:, last].sum(1)

    # controle: m = 1 geeft de modelbijdrage van het laatste jaar
    for c in paid:
        j = ch.index(c)
        ref = W.cc[:, last, j].sum(1) + O.cc[perm][:, last, j].sum(1)
        assert np.allclose(contrib52(c, 1.0), ref, rtol=1e-6), c

    grid_m = np.linspace(0, 2.2, 45)
    table = {c: np.stack([contrib52(c, m) for m in grid_m], 1) for c in paid}   # S x M
    table_mean = {c: table[c].mean(0) for c in paid}

    def f_mean(c, m):
        return np.interp(m, grid_m, table_mean[c])

    def f_draws(c, m):
        t = table[c]
        k = np.clip(np.searchsorted(grid_m, m) - 1, 0, len(grid_m) - 2)
        w = (m - grid_m[k]) / (grid_m[k + 1] - grid_m[k])
        return t[:, k] * (1 - w) + t[:, k + 1] * w

    for c in paid:
        base = f_draws(c, 1.0)
        up = f_draws(c, 1.1)
        kan[c]["mroas_totaal"] = q((up - base) / (0.1 * spend52[c]))
        kan[c]["roas_totaal_laatste_jaar"] = q(base / spend52[c])

    huidig_tot = sum(f_draws(c, 1.0) for c in paid)
    B = sum(spend52.values())

    def optimise(total_factor: float, g: float | None) -> dict:
        lo, hi = [], []
        for c in paid:
            l, h = (0.0, 2.0) if g is None else (max(0.0, 1 - g), min(2.0, 1 + g))
            if c == "tv":
                l = max(l, 0.6)
            lo.append(l)
            hi.append(h)
        s = np.array([spend52[c] for c in paid])
        x0 = np.clip(np.full(len(paid), total_factor), lo, hi)
        cons = [{"type": "eq", "fun": lambda m: (m * s).sum() / B - total_factor}]
        obj = lambda m: -sum(f_mean(c, m[k]) for k, c in enumerate(paid)) / 1e6
        r = minimize(obj, x0, bounds=list(zip(lo, hi)), constraints=cons, method="SLSQP",
                     options={"maxiter": 500, "ftol": 1e-10})
        m = r.x
        tot = sum(f_draws(c, m[k]) for k, c in enumerate(paid))
        extra = tot - huidig_tot
        return {"budgetfactor": total_factor, "vangrail": g, "geslaagd": bool(r.success),
                "factor": {c: float(m[k]) for k, c in enumerate(paid)},
                "besteding": {c: float(m[k] * spend52[c]) for k, c in enumerate(paid)},
                "extra_omzet": q(extra), "kans_beter": float((extra > 0).mean()),
                "extra_besteding": float((m * s).sum() - B)}

    scen = []
    for tf in (0.9, 1.0, 1.1):
        for g in (0.10, 0.25, 0.50, None):
            scen.append(optimise(tf, g))
    # ter vergelijking: alles naar rato schalen zonder herverdeling
    naar_rato = {tf: q(sum(f_draws(c, tf) for c in paid) - huidig_tot) for tf in (0.9, 1.1)}
    res["budget"] = {"huidig_besteding": spend52, "huidig_totaal": B, "huidig_bijdrage": q(huidig_tot),
                     "scenarios": scen, "naar_rato": naar_rato,
                     "uitgangspunten": "laatste 52 weken; elk kanaal houdt zijn eigen weekpatroon en wordt "
                                       "met één factor geschaald; tv minimaal 0,6x; elk kanaal maximaal 2x; "
                                       "e-mail, merkzoeken en affiliate blijven buiten de herverdeling"}

    # ---- platform-ROAS (wat het advertentieplatform zelf rapporteert) ----
    plat = {"meta": "meta_platform_omzet", "search_generic": "google_search_generic_platform_omzet",
            "shopping_pmax": "google_shopping_platform_omzet", "search_brand": "google_search_brand_platform_omzet",
            "affiliate": "affiliate_omzet"}
    res["platform"] = {c: {"platform_roas": float(df[col].sum() / df[c].sum()),
                           "mmm_roas_online": kan[c]["roas_online"] if c in kan else None,
                           "mmm_roas_totaal": kan[c]["roas_totaal"] if c in kan else None}
                       for c, col in plat.items()}

    # ---- priors tegenover posteriors ----
    pr = json.loads((ROOT / "mmm-workspace" / "priors" / f"{RUN_W}.json").read_text())
    mc = pr["model_config"]
    pp = {}
    for i, c in enumerate(ch):
        a_, b_ = mc["adstock_alpha"]["alpha"][i], mc["adstock_alpha"]["beta"][i]
        pp[c] = {"alpha_prior_gem": a_ / (a_ + b_), "alpha_post": q(W.alpha[:, i]),
                 "lam_prior_gem": mc["saturation_lam"]["alpha"][i] / mc["saturation_lam"]["beta"][i],
                 "lam_post": q(W.lam[:, i]),
                 "beta_prior": ({"mediaan": float(np.exp(mc["saturation_beta"]["mu"][i])),
                                 "sigma": mc["saturation_beta"]["sigma"]}
                                if mc["saturation_beta"]["distribution"] == "LogNormal"
                                else {"sigma": mc["saturation_beta"]["sigma"][i]}),
                 "beta_post": q(W.beta[:, i]),
                 "structuur": pr.get("structure", {}).get(c, {})}
    res["runs"] = {"winkel": RUN_W, "online": RUN_O}
    res["roas_prior"] = {"winkel": pr.get("roas_prior"),
                         "online": json.loads((ROOT / "mmm-workspace" / "priors" / f"{RUN_O}.json")
                                              .read_text()).get("roas_prior")}
    res["priors"] = {"kanaal": pp, "overig": {k: v for k, v in mc.items()
                                              if k not in ("adstock_alpha", "saturation_lam", "saturation_beta")}}

    # ---- cross-validatie ----
    cvs = sorted((ROOT / "mmm-workspace" / "cv").glob("*/cv_summary.json"))
    res["cv"] = json.loads(cvs[-1].read_text()) if cvs else None
    if res["cv"]:
        for fo in res["cv"]["folds"]:
            rp = ROOT / "mmm-workspace" / "runs" / fo["run_id"] / "results.json"
            if not rp.exists():
                continue
            se = json.loads(rp.read_text())["series"]
            idx = [i for i, h in enumerate(se["holdout"]) if h]
            fo["forecast"] = {k: [se[src][i] for i in idx] for k, src in
                              (("date", "dates"), ("mean", "expected_mean"), ("p05", "expected_p05"),
                               ("p95", "expected_p95"), ("actual", "actual"))}

    # ---- data voor kanaalpagina's ----
    res["weekreeks"] = {"datum": df.date.dt.strftime("%Y-%m-%d").tolist(),
                        **{c: df[c].round(2).tolist() for c in paid + GELD_KANALEN_UIT_MODEL + ["email_sends"]},
                        "omzet_winkel": df.omzet_winkel.tolist(), "omzet_online": df.omzet_online.tolist()}
    res["bijdrage_week"] = {c: {"winkel": W.cc[:, :, i].mean(0).tolist(),
                                "online": O.cc[:, :, i].mean(0).tolist()} for i, c in enumerate(ch)}

    (OUT / "analyse.json").write_text(json.dumps(res, indent=1, default=float))
    print("klaar:", OUT / "analyse.json", "| l_max", W.l_max)


if __name__ == "__main__":
    main()
