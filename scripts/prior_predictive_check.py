"""Prior predictive check voor de spec in mmm-workspace/ (fase 7).

Bouwt het pymc-marketing-model met de priors uit mmm-workspace/priors/model_config.json,
trekt uit alleen de priors (nog zonder naar de uitkomst te kijken) gesimuleerde reeksen en
rapporteert of die physiek mogelijk zijn:
  - dekking: valt de waargenomen target binnen de 90%-band van de simulaties?
  - breedte: hoeveel keer breder is die band dan de spreiding in de data?
  - aandeel media: welk deel van de target schrijven de priors aan media toe?
  - kosten per extra eenheid per kanaal (alleen kanalen met kosten).
  - negatieve voorspellingen (een negatief aantal leads is onmogelijk).

Draaien:  .venv-mmm/bin/python scripts/prior_predictive_check.py [aantal_trekkingen]
Uitvoer:  mmm-workspace/priors/prior_predictive_check.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))

from agent_mmm.model_factory import build_mmm, prepare_data  # noqa: E402
from agent_mmm.spec import load_spec  # noqa: E402
from agent_mmm.utils.io import load_data, parse_dates  # noqa: E402

SEED = 20261206


def q(a: np.ndarray, p: float) -> float:
    return float(np.percentile(a, p))


def main(samples: int = 1000) -> int:
    ws = ROOT / "mmm-workspace"
    spec = load_spec(ws / "spec.yaml")
    priors = json.loads((ws / "priors" / "model_config.json").read_text())
    raw = parse_dates(load_data(ROOT / spec.data_path), spec.date_column)
    X, y = prepare_data(spec, df=raw)
    model = build_mmm(spec, priors=priors, df=raw)
    model.build_model(X, y)
    model.sample_prior_predictive(X=X, y=y, samples=samples, extend_idata=True, random_seed=SEED)

    idata = model.idata
    scale = float(model.get_scales_as_xarray()["target_scale"])
    pp = idata["prior_predictive"]
    var = spec.target_column if spec.target_column in pp else list(pp.data_vars)[0]
    sim = np.asarray(pp[var]).reshape(-1, len(y)) * scale
    obs = y.to_numpy(dtype=float)

    lo, hi = np.percentile(sim, 5, axis=0), np.percentile(sim, 95, axis=0)
    out: dict = {
        "samples": samples,
        "random_seed": SEED,
        "observed": {"min": obs.min(), "median": float(np.median(obs)), "max": obs.max()},
        "coverage_90": float(np.mean((obs >= lo) & (obs <= hi))),
        "band_width_vs_data_range": float(np.mean(hi - lo) / (obs.max() - obs.min())),
        "simulated_weekly_target": {"p05": q(sim, 5), "p50": q(sim, 50), "p95": q(sim, 95)},
        "share_negative_weeks": float(np.mean(sim < 0)),
    }

    prior = idata["prior"]
    if "channel_contribution" in prior:
        cc = np.asarray(prior["channel_contribution"]) * scale  # (chain, draw, date, channel)
        cc = cc.reshape(-1, cc.shape[-2], cc.shape[-1])
        channels = list(prior["channel_contribution"].coords["channel"].values)
        total_media = cc.sum(axis=(1, 2))
        out["media_share_of_target"] = {
            "p05": q(total_media / obs.sum(), 5),
            "p50": q(total_media / obs.sum(), 50),
            "p95": q(total_media / obs.sum(), 95),
        }
        per = {}
        for i, ch in enumerate(channels):
            meta = next(c for c in spec.channels if c.model_input_column == ch)
            contrib = cc[:, :, i].sum(axis=1)
            row = {"contribution_p05": q(contrib, 5), "contribution_p50": q(contrib, 50),
                   "contribution_p95": q(contrib, 95)}
            if meta.spend_column:
                spend = float(raw[meta.spend_column].sum())
                cpl = spend / np.maximum(contrib, 1e-9)
                row.update({"spend": spend, "cost_per_unit_p05": q(cpl, 5),
                            "cost_per_unit_p50": q(cpl, 50), "cost_per_unit_p95": q(cpl, 95)})
            per[ch] = row
        out["per_channel"] = per

    path = ws / "priors" / "prior_predictive_check.json"
    path.write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps(out, indent=2, default=lambda v: round(float(v), 3)))
    print(f"\nOpgeslagen: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000))
