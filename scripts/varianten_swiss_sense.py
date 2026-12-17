"""Zet modelvarianten naast elkaar op rekenwerk, voorspelkracht en plausibiliteit (niet op de waarheid).

Gebruik: .venv-mmm/bin/python scripts/varianten_swiss_sense.py <run_id> [<run_id> ...]
"""
import json
import sys
from pathlib import Path

import arviz as az
import numpy as np

RUNS = Path(__file__).resolve().parents[1] / "mmm-workspace" / "runs"
for rid in sys.argv[1:]:
    r = json.loads((RUNS / rid / "results.json").read_text())
    m = json.loads((RUNS / rid / "metrics.json").read_text())
    dt = az.from_netcdf(RUNS / rid / "model.nc")
    div = int(dt["sample_stats"]["diverging"].sum())
    names = [v for v in ("saturation_lam", "saturation_beta", "adstock_alpha", "gamma_control",
                         "gamma_fourier", "y_sigma") if v in dt["posterior"]]
    rh = float(az.summary(dt, var_names=names, kind="diagnostics")["r_hat"].max())
    f = r["fit"]
    roas = {k: round(v["roas"]["mean"], 2) for k, v in r["channel_summary"].items() if v.get("roas")}
    print(f"{rid}: divergenties {div}, max R-hat {rh:.3f}, R2 in {m.get('r2_insample')}, "
          f"R2 holdout {f.get('r2_holdout') and round(f['r2_holdout'], 3)}, MAPE holdout "
          f"{f.get('mape_holdout') and round(f['mape_holdout'], 3)}, media-aandeel "
          f"{1 - r['baseline_share']['mean']:.2f} [{1 - r['baseline_share']['p95']:.2f}-{1 - r['baseline_share']['p05']:.2f}]")
    print("   ROAS", roas)
