"""Fit een Swiss Sense-modelvariant op alle data.

Gebruik:
  .venv-mmm/bin/python scripts/fit_swiss_sense.py <spec.yaml> <run_id> [quick|final]

De priors worden per spec opnieuw afgeleid uit de catalogus (prior_engine), zodat
een variant met andere kanalen of seizoensgolven passende priors krijgt. Ze worden
bewaard naast de run (priors.json) en in mmm-workspace/priors/<run_id>.json.
"""
import json
import logging
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))

from agent_mmm.fit_runner import SAMPLER_FINAL, SAMPLER_QUICK, run_fit  # noqa: E402
from agent_mmm.prior_engine import recommend_priors  # noqa: E402
from agent_mmm.spec import load_spec  # noqa: E402

logging.basicConfig(level=logging.WARNING)
spec_path, run_id = Path(sys.argv[1]), sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "final"
spec = load_spec(spec_path)
rec = recommend_priors(spec, base=str(ROOT))
priors = rec["model_config"]
pdir = ROOT / "mmm-workspace" / "priors"
pdir.mkdir(parents=True, exist_ok=True)
(pdir / f"{run_id}.json").write_text(json.dumps(rec, indent=1, default=str))
(pdir / f"{run_id}_model_config.json").write_text(json.dumps(priors, indent=1, default=str))
t = time.time()
m = run_fit(spec, priors=rec,  # volledige aanbeveling: model_config + structuur (l_max per kanaal)
            sampler_config=SAMPLER_FINAL if mode == "final" else SAMPLER_QUICK,
            base=str(ROOT), run_id=run_id, holdout=None)
print("tijd", round(time.time() - t), "s")
print(json.dumps({k: m.get(k) for k in ["prior_pc", "calibration", "results_path", "results_error", "model_path"]},
                 indent=1, default=str))
