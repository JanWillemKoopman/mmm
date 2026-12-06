"""Time-slice cross-validation for an agent-mmm spec (rolling origin).

Each fold fits the SAME model as /mmm-model-doorrekenen (agent_mmm.fit_runner.run_fit) on the
first n_train periods, forecasts the next `horizon` periods, and records the
out-of-sample error plus the channel ROAS estimated in that fold. Stable ROAS
across folds and a small train-vs-test gap are what make a model trustworthy.

Usage (repo root):
    .venv-mmm/bin/python scripts/cv_time_slice.py --n-init 65 --horizon 13 --step 13

Writes mmm-workspace/cv/<cv_id>/cv_summary.json and cv_report.md.
Can run unchanged on Modal: it only needs the repo, the spec and the data.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from agent_mmm.fit_runner import SAMPLER_CV, run_fit  # noqa: E402
from agent_mmm.spec import load_spec  # noqa: E402
from agent_mmm.utils.io import load_data  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="mmm-workspace/spec.yaml")
    ap.add_argument("--priors", default="mmm-workspace/priors/model_config.json")
    ap.add_argument("--n-init", type=int, default=None, help="periods in the first training fold")
    ap.add_argument("--horizon", type=int, default=None)
    ap.add_argument("--step", type=int, default=None)
    ap.add_argument("--draws", type=int, default=SAMPLER_CV["draws"])
    ap.add_argument("--tune", type=int, default=SAMPLER_CV["tune"])
    ap.add_argument("--chains", type=int, default=SAMPLER_CV["chains"])
    ap.add_argument("--target-accept", type=float, default=SAMPLER_CV["target_accept"])
    args = ap.parse_args()

    spec = load_spec(args.spec)
    v = spec.validation
    n_init = args.n_init or v.cv_n_init
    horizon = args.horizon or v.cv_forecast_horizon
    step = args.step or v.cv_step_size
    priors = json.loads(Path(args.priors).read_text())
    sampler = {"draws": args.draws, "tune": args.tune, "chains": args.chains,
               "target_accept": args.target_accept}

    df = load_data(spec.data_path)
    df[spec.date_column] = pd.to_datetime(df[spec.date_column])
    df = df.sort_values(spec.date_column).reset_index(drop=True)
    n = len(df)
    cuts = list(range(n_init, n - horizon + 1, step))
    if not cuts:
        sys.exit(f"No folds: n={n}, n_init={n_init}, horizon={horizon}")

    cv_id = datetime.now().strftime("%Y-%m-%dT%H-%M") + "_cv"
    out = Path("mmm-workspace/cv") / cv_id
    out.mkdir(parents=True, exist_ok=True)

    folds = []
    for i, cut in enumerate(cuts, 1):
        fold_data = out / f"fold{i}_data.csv"
        df.iloc[: cut + horizon].to_csv(fold_data, index=False)
        fold_spec = spec.model_copy(update={"data_path": str(fold_data)})
        run_id = f"{cv_id}_fold{i}"
        print(f"[fold {i}/{len(cuts)}] train 1..{cut} "
              f"({df[spec.date_column][0]:%Y-%m-%d}..{df[spec.date_column][cut-1]:%Y-%m-%d}), "
              f"test {cut+1}..{cut+horizon}", flush=True)
        m = run_fit(fold_spec, priors=priors, sampler_config=sampler, base=".",
                    run_id=run_id, holdout=horizon, skip_prior_pc=True)
        res = json.loads(Path(m["results_path"]).read_text())
        folds.append({
            "fold": i,
            "train_periods": cut,
            "train_end": str(df[spec.date_column][cut - 1].date()),
            "test_start": str(df[spec.date_column][cut].date()),
            "test_end": str(df[spec.date_column][cut + horizon - 1].date()),
            "r2_train": m.get("r2_insample"),
            **{k: v for k, v in (m.get("holdout_fit") or {}).items()},
            # Kanalen zonder kosten (organisch) hebben geen ROAS.
            "roas": {ch: s["roas"] for ch, s in res["channel_summary"].items() if s.get("roas")},
            "kpi_kind": res.get("kpi_kind"),
            "diagnostics": res.get("diagnostics"),
            "baseline_share": res.get("baseline_share"),
            "run_id": run_id,
        })
        fold_data.unlink()  # the slice is reproducible from the source data

    r2_test = [f["r2_holdout"] for f in folds if f.get("r2_holdout") is not None]
    mape = [f["mape_holdout"] for f in folds if f.get("mape_holdout") is not None]
    r2_train = [f["r2_train"] for f in folds if f.get("r2_train") is not None]
    summary = {
        "cv_id": cv_id,
        "spec": args.spec,
        "n_periods": n,
        "n_init": n_init, "horizon": horizon, "step": step,
        "sampler": sampler,
        "folds": folds,
        "r2_cv": float(np.mean(r2_test)) if r2_test else None,
        "mape_cv": float(np.mean(mape)) if mape else None,
        "r2_train_mean": float(np.mean(r2_train)) if r2_train else None,
    }
    if summary["r2_cv"] is not None and summary["r2_train_mean"] is not None:
        summary["overfit_gap"] = summary["r2_train_mean"] - summary["r2_cv"]
    (out / "cv_summary.json").write_text(json.dumps(summary, indent=2, default=str))

    lines = [f"# Time-slice cross-validation `{cv_id}`", "",
             f"{len(folds)} folds · eerste trainingsperiode {n_init} · horizon {horizon} · stap {step} · "
             f"sampler {sampler}", "",
             "| Fold | Training t/m | Test | R² train | R² test | MAPE test | Divergenties | max R-hat | min ESS |",
             "|---|---|---|---|---|---|---|---|---|"]
    for f in folds:
        lines.append(f"| {f['fold']} | {f['train_end']} | {f['test_start']} – {f['test_end']} | "
                     f"{f['r2_train']:.3f} | {f.get('r2_holdout', float('nan')):.3f} | "
                     f"{f.get('mape_holdout', float('nan')):.1%} | "
                     f"{(f.get('diagnostics') or {}).get('divergences', '–')} | "
                     f"{(f.get('diagnostics') or {}).get('max_rhat', float('nan')):.3f} | "
                     f"{(f.get('diagnostics') or {}).get('min_ess', float('nan')):.0f} |")
    lines += ["", f"**Gemiddeld:** R² test {summary['r2_cv']:.3f}, MAPE test {summary['mape_cv']:.1%}, "
                  f"verschil train−test {summary.get('overfit_gap', float('nan')):.3f}", "",
              ]
    # Bij een niet-monetaire target (leads) is 'ROAS' = extra eenheden per euro; we tonen dan
    # kosten per extra eenheid (1/ROAS), waarbij de 5%- en 95%-grens van plaats wisselen.
    per_unit = folds and folds[0].get("kpi_kind") not in (None, "revenue", "monetary")
    lines += [("## Kosten per extra eenheid per fold (1 / gemiddelde opbrengst per euro [90%-band])" if per_unit
               else "## ROAS per fold (gemiddelde [5% – 95%])"), "",
              "| Kanaal | " + " | ".join(f"Fold {f['fold']}" for f in folds) + " |",
              "|---|" + "---|" * len(folds)]
    for ch in spec.channel_columns():
        cells = []
        for f in folds:
            r = f["roas"].get(ch)
            if not r:
                cells.append("–")
            elif per_unit:
                cells.append(f"€ {1 / r['mean']:.0f} [€ {1 / r['p95']:.0f} – € {1 / r['p05']:.0f}]")
            else:
                cells.append(f"{r['mean']:.2f} [{r['p05']:.2f} – {r['p95']:.2f}]")
        if any(c != "–" for c in cells):
            lines.append(f"| {ch} | " + " | ".join(cells) + " |")
    (out / "cv_report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nCV_SUMMARY {out / 'cv_summary.json'}")


if __name__ == "__main__":
    main()
