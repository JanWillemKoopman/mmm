"""Run one pymc-marketing fit on Modal when this machine is too small (see lib/mmm_ai/rekenkracht.py).

The fit is the same as /mmm-model-doorrekenen runs here (lib/mmm_ai/fit_runner.run_fit), at the same
pinned versions (requirements-lock.txt), on a larger Modal machine. The spec, the priors and the data
file are sent along with the call; the finished run folder (model.nc, metrics.json, results.json)
comes back into mmm-workspace/runs/<run_id>/ as if it had been fitted here. Nothing is stored on
Modal after the call.

Run it with the Modal client, without installing it in .venv-mmm (set up with /mmm-modal-inrichten):

    uvx --from modal modal run scripts/modal_fit.py --profiel final
    uvx --from modal modal run scripts/modal_fit.py --profiel quick --holdout auto
    MMM_MODAL_CPU=16 MMM_MODAL_GB=64 uvx --from modal modal run scripts/modal_fit.py --profiel final

Login: MODAL_TOKEN_ID and MODAL_TOKEN_SECRET as environment variables (never in git).
This file imports only the standard library and modal at the top: the MMM code runs remotely.
"""
from __future__ import annotations

import io
import json
import os
import tarfile
from pathlib import Path

import modal

REPO = Path(__file__).resolve().parents[1]
CPU = float(os.environ.get("MMM_MODAL_CPU", "8"))
GB = int(os.environ.get("MMM_MODAL_GB", "32"))
TIMEOUT_H = int(os.environ.get("MMM_MODAL_UUR", "6"))

PROFIELEN = {
    "smoke": {"draws": 200, "tune": 300, "chains": 2, "target_accept": 0.90},
    "quick": {"draws": 500, "tune": 1000, "chains": 4, "target_accept": 0.90},
    "cv": {"draws": 1000, "tune": 1500, "chains": 4, "target_accept": 0.95},
    "final": {"draws": 2000, "tune": 3000, "chains": 4, "target_accept": 0.97},
}

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install_from_requirements(str(REPO / "requirements-lock.txt"))
    .env({"PYTHONPATH": "/root/lib"})
    .add_local_dir(str(REPO / "lib"), remote_path="/root/lib")
)

app = modal.App("mmm-ai-fit", image=image)


@app.function(cpu=CPU, memory=GB * 1024, timeout=TIMEOUT_H * 3600)
def fit_op_modal(spec_yaml: str, priors_json: str, data_naam: str, data: bytes, sampler: dict,
                 holdout, run_id: str | None) -> bytes:
    import tempfile

    import yaml

    from mmm_ai.fit_runner import run_fit
    from mmm_ai.spec import MMMSpec

    werk = Path(tempfile.mkdtemp())
    os.chdir(werk)
    (werk / "invoer").mkdir()
    (werk / "invoer" / data_naam).write_bytes(data)
    spec_dict = yaml.safe_load(spec_yaml)
    spec_dict["data_path"] = f"invoer/{data_naam}"
    spec = MMMSpec.model_validate(spec_dict)

    metrics = run_fit(spec, priors=json.loads(priors_json), sampler_config=sampler, base=".",
                      holdout=holdout, run_id=run_id)
    run_dir = Path(metrics.get("model_path") or "").parent
    if not run_dir.is_dir():
        run_dir = next((werk / "mmm-workspace" / "runs").iterdir())
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        tar.add(run_dir, arcname=run_dir.name)
    return buf.getvalue()


@app.local_entrypoint()
def main(profiel: str = "quick", holdout: str = "", run_id: str = "", workspace: str = "mmm-workspace"):
    ws = Path(workspace)
    spec_p, priors_p = ws / "spec.yaml", ws / "priors" / "model_config.json"
    for p in (spec_p, priors_p):
        if not p.exists():
            raise SystemExit(f"{p} ontbreekt. Doe eerst de stappen tot en met de verwachtingen vooraf (priors).")
    spec_yaml = spec_p.read_text(encoding="utf-8")
    data_path = None
    for line in spec_yaml.splitlines():  # avoid a yaml dependency locally
        if line.startswith("data_path:"):
            data_path = line.split(":", 1)[1].strip().strip("'\"")
    if not data_path or not Path(data_path).exists():
        raise SystemExit(f"Databestand uit spec.yaml niet gevonden: {data_path!r}")
    sampler = PROFIELEN[profiel]
    hold = None if holdout in ("", "0", "none") else ("auto" if holdout == "auto" else int(holdout))

    print(f"Modal: {CPU:g} kernen, {GB} GB, profiel {profiel}. De eerste keer bouwt Modal de software "
          f"(enkele minuten); daarna start het sneller.")
    blob = fit_op_modal.remote(spec_yaml, priors_p.read_text(encoding="utf-8"), Path(data_path).name,
                               Path(data_path).read_bytes(), sampler, hold, run_id or None)

    runs = ws / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        naam = tar.getnames()[0].split("/")[0]
        tar.extractall(runs, filter="data")
    d = runs / naam
    m_p = d / "metrics.json"
    if m_p.exists():  # paths inside point to the Modal machine; make them local
        m = json.loads(m_p.read_text())
        for k in ("model_path", "idata_path"):
            if m.get(k):
                m[k] = str(d / "model.nc")
        if m.get("results_path"):
            m["results_path"] = str(d / "results.json")
        m["gerekend_op"] = f"modal ({CPU:g} cpu, {GB} GB)"
        m_p.write_text(json.dumps(m, indent=2, default=str))
    print(f"Klaar: {d}")
