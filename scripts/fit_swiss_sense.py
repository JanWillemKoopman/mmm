"""Fit een Swiss Sense-modelvariant.

Gebruik:
  .venv-mmm/bin/python scripts/fit_swiss_sense.py <spec.yaml> <run_id> [--mode quick|final]
      [--roas-mediaan 1.0] [--roas-sigma 0.8] [--fourier N] [--geen-tvi] [--tvi-ls 52] [--holdout 13]

Priors
------
De structuur en de priors voor naijleffect (adstock) en verzadiging komen uit de catalogus
(prior_engine). De prior voor de sterkte van elk kanaal (saturation_beta) wordt met
--roas-mediaan vervangen door een prior in ROAS-termen: voor elk betaald kanaal dezelfde
verwachting vooraf ("een euro levert rond X euro omzet op"), LogNormaal met breedte
--roas-sigma. De omrekening naar beta gebruikt de werkelijke bestedingsreeks, de schaal van
het model (maximum per kolom), het gemiddelde naijleffect en de gemiddelde verzadiging uit de
catalogus. Een priorcontrole trekt alle drie de parameters uit hun prior en rapporteert de
ROAS die daaruit volgt (mmm-workspace/priors/<run_id>_roas_prior.md).

Basisniveau
-----------
Staat in de spec trend.kind = time_varying_intercept, dan krijgt het basisniveau een langzaam
meebewegende factor (HSGP) met lengteschaal --tvi-ls weken.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))

from agent_mmm.fit_runner import SAMPLER_FINAL, SAMPLER_QUICK, run_fit  # noqa: E402
from agent_mmm.prior_engine import recommend_priors  # noqa: E402
from agent_mmm.spec import TrendKind, load_spec  # noqa: E402

SEED = 20261217


def adstock(x: np.ndarray, alpha: np.ndarray, l_max: int) -> np.ndarray:
    """Genormaliseerde geometrische adstock; x (T,), alpha (S,) -> (S, T)."""
    alpha = np.atleast_1d(alpha)[:, None]
    w = alpha ** np.arange(l_max)[None, :]
    w = w / w.sum(axis=1, keepdims=True)
    out = np.zeros((alpha.shape[0], len(x)))
    for k in range(l_max):
        out[:, k:] += w[:, [k]] * x[None, : len(x) - k]
    return out


def roas_prior(rec: dict, spec, mediaan: float, sigma: float,
               strak: dict[str, float] | None = None) -> tuple[dict, list[str]]:
    strak = strak or {}
    df = pd.read_csv(ROOT / spec.data_path)
    mc = rec["model_config"]
    kanalen = mc["_metadata"]["channel_order"]
    assert kanalen == spec.channel_columns(), (kanalen, spec.channel_columns())
    betaald = {c.column for c in spec.channels if c.role.value == "paid_media"}
    ts = float(df[spec.target_column].abs().max())
    l_max = max(int(s.get("l_max", 8)) for s in rec["structure"].values())
    aa, ab = np.array(mc["adstock_alpha"]["alpha"]), np.array(mc["adstock_alpha"]["beta"])
    la, lb = np.array(mc["saturation_lam"]["alpha"]), np.array(mc["saturation_lam"]["beta"])
    oud_sigma = np.array(mc["saturation_beta"]["sigma"])
    mu = np.zeros(len(kanalen))
    for i, c in enumerate(kanalen):
        if c in betaald:
            x = df[c].to_numpy(float)
            xs = x / x.max()
            ad = adstock(xs, np.array([aa[i] / (aa[i] + ab[i])]), l_max)[0]
            s_ = np.tanh((la[i] / lb[i]) * ad / 2).sum()
            mu[i] = np.log(mediaan * x.sum() / (ts * s_))
        else:  # organisch kanaal zonder kosten: zelfde mediaan als de catalogusprior
            mu[i] = np.log(0.674 * oud_sigma[i])
    sig = [float(strak.get(c, sigma)) for c in kanalen]
    mc["saturation_beta"] = {"distribution": "LogNormal", "mu": [round(float(v), 4) for v in mu],
                             "sigma": sig if strak else sigma, "dims": "channel"}

    # priorcontrole: ROAS die volgt uit alle drie de priors samen
    rng = np.random.default_rng(SEED)
    n = 2000
    regels = [f"# Priorcontrole ROAS (`{spec.target_column}`)", "",
              f"Uitgangspunt: voor elk betaald kanaal een ROAS-mediaan van {mediaan} met LogNormaal-breedte {sigma}. "
              "Hieronder de ROAS die volgt als naijleffect, verzadiging en sterkte samen uit hun prior worden "
              "getrokken (2.000 trekkingen)." + (f" Strakkere breedte voor kanalen waarvan het budget de vraag volgt: {strak}." if strak else ""), "",
              "| Kanaal | Mediaan | 5% | 95% |", "|---|---|---|---|"]
    for i, c in enumerate(kanalen):
        if c not in betaald:
            continue
        x = df[c].to_numpy(float)
        a = rng.beta(aa[i], ab[i], n)
        lam = rng.gamma(la[i], 1 / lb[i], n)
        beta = np.exp(rng.normal(mu[i], sig[i], n))
        ad = adstock(x / x.max(), a, l_max)
        roas = beta * ts * np.tanh(lam[:, None] * ad / 2).sum(axis=1) / x.sum()
        q = np.percentile(roas, [50, 5, 95])
        regels.append(f"| {c} | {q[0]:.2f} | {q[1]:.2f} | {q[2]:.2f} |")
    rec["roas_prior"] = {"mediaan": mediaan, "sigma": sigma, "strak": strak, "l_max": l_max}
    return rec, regels


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("run_id")
    ap.add_argument("--mode", default="final", choices=["quick", "final"])
    ap.add_argument("--roas-mediaan", type=float, default=None)
    ap.add_argument("--roas-sigma", type=float, default=0.8)
    ap.add_argument("--strak", default="", help="kanaal=sigma,... strakkere priorbreedte (vraagvolgend budget)")
    ap.add_argument("--fourier", type=int, default=None)
    ap.add_argument("--geen-tvi", action="store_true")
    ap.add_argument("--tvi-ls", type=float, default=52.0)
    ap.add_argument("--holdout", type=int, default=None)
    args = ap.parse_args()

    logging.basicConfig(level=logging.WARNING)
    spec = load_spec(Path(args.spec))
    if args.fourier is not None:
        spec = spec.model_copy(update={"seasonality": spec.seasonality.model_copy(
            update={"yearly_fourier_modes": args.fourier})})
    if args.geen_tvi:
        spec = spec.model_copy(update={"trend": spec.trend.model_copy(update={"kind": TrendKind.none})})

    rec = recommend_priors(spec, base=str(ROOT))
    pdir = ROOT / "mmm-workspace" / "priors"
    pdir.mkdir(parents=True, exist_ok=True)
    if args.roas_mediaan is not None:
        strak = {k: float(v) for k, v in (d.split('=') for d in args.strak.split(',') if d)}
        rec, regels = roas_prior(rec, spec, args.roas_mediaan, args.roas_sigma, strak)
        (pdir / f"{args.run_id}_roas_prior.md").write_text("\n".join(regels) + "\n")
        print("\n".join(regels))
    if spec.trend.kind == TrendKind.time_varying_intercept:
        rec["model_config"]["intercept_tvp_config"] = {"m": 40, "L": None, "eta_lam": 1.0,
                                                       "ls_mu": args.tvi_ls, "ls_sigma": 10.0}
    rec["variant"] = {"spec": args.spec, "fourier": spec.seasonality.yearly_fourier_modes,
                      "trend": spec.trend.kind.value, "roas_mediaan": args.roas_mediaan,
                      "roas_sigma": args.roas_sigma, "tvi_ls": args.tvi_ls, "holdout": args.holdout}
    (pdir / f"{args.run_id}.json").write_text(json.dumps(rec, indent=1, default=str))
    (pdir / f"{args.run_id}_model_config.json").write_text(json.dumps(rec["model_config"], indent=1, default=str))

    t = time.time()
    m = run_fit(spec, priors=rec,  # volledige aanbeveling: model_config + structuur (l_max per kanaal)
                sampler_config=SAMPLER_FINAL if args.mode == "final" else SAMPLER_QUICK,
                base=str(ROOT), run_id=args.run_id, holdout=args.holdout)
    print("tijd", round(time.time() - t), "s")
    print(json.dumps({k: m.get(k) for k in ["r2_insample", "mape_insample", "holdout_fit", "results_path",
                                            "results_error", "metrics_error"]}, indent=1, default=str))


if __name__ == "__main__":
    main()
