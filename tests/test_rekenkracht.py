"""The compute check decides between this session, the background, and Modal."""
from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path

from mmm_ai import rekenkracht as rk

ROOT = Path(__file__).resolve().parents[1]
CLOUD = rk.Machine(cpu=4, ram_gb=16, schijf_vrij_gb=30, cloud=True)


def test_calibration_run_fits_here_and_is_not_underestimated():
    # Measured: 156 weeks, 8 channels, final profile, 4 cores -> 197 s in all, model.nc 217 MB.
    r = rk.schat(156, 8, profiel="final", m=CLOUD)
    assert r.oordeel == "hier"
    assert 197 / 60 <= r.minuten <= 3 * 197 / 60
    assert 150 <= r.model_mb <= 400


def test_many_cv_fits_go_to_the_background():
    r = rk.schat(156, 8, profiel="cv", runs=12, m=CLOUD)
    assert r.oordeel == "achtergrond" and rk.VOORGROND_S / 60 < r.minuten <= rk.ACHTERGROND_S / 60


def test_regional_model_too_big_for_the_session_recommends_modal():
    r = rk.schat(156, 10, regio=40, profiel="final", m=CLOUD)
    assert r.oordeel == "modal"
    assert any(x.startswith("geheugen") for x in r.redenen)
    assert "Modal" in r.advies and "/mmm-modal-inrichten" in r.advies


def test_too_long_recommends_modal_even_with_enough_memory():
    r = rk.schat(156, 8, profiel="final", runs=60, m=rk.Machine(cpu=4, ram_gb=64, schijf_vrij_gb=500, cloud=True))
    assert r.oordeel == "modal" and any(x.startswith("tijd") for x in r.redenen)


def test_fewer_cores_than_chains_takes_longer():
    snel = rk.schat(156, 8, profiel="quick", m=CLOUD)
    traag = rk.schat(156, 8, profiel="quick", m=rk.Machine(cpu=2, ram_gb=16, schijf_vrij_gb=30, cloud=True))
    assert traag.minuten > snel.minuten


def test_after_a_crash_only_memory_or_time_points_to_modal():
    assert rk.na_fout(137)["modal"] and rk.na_fout(137)["oorzaak"] == "geheugen"
    assert rk.na_fout(1, "numpy.core._exceptions._ArrayMemoryError: MemoryError")["modal"]
    assert rk.na_fout(124)["oorzaak"] == "tijd"
    other = rk.na_fout(1, "KeyError: 'spend_tv'")
    assert not other["modal"] and other["oorzaak"] == "anders"


def test_cli_reads_the_shape_from_spec_and_data(tmp_path):
    data = tmp_path / "data.csv"
    data.write_text("week,y,a,b\n" + "\n".join(f"2024-01-{i:02d},1,2,3" for i in range(1, 105)) + "\n")
    spec = tmp_path / "spec.yaml"
    spec.write_text(f"data_path: {data}\nchannels:\n  - column: a\n  - column: b\n")
    out = subprocess.run([sys.executable, "-I", str(ROOT / "lib/mmm_ai/rekenkracht.py"), "check", "--spec",
                          str(spec), "--profiel", "quick", "--json"], capture_output=True, text=True, check=True)
    r = json.loads(out.stdout)
    assert r["invoer"]["weken"] == 104 and r["invoer"]["kanalen"] == 2 and r["oordeel"] in ("hier", "achtergrond")


def test_profiles_match_the_fit_runner():
    from mmm_ai import fit_runner as fr

    assert rk.PROFIELEN["quick"] == fr.SAMPLER_QUICK
    assert rk.PROFIELEN["cv"] == fr.SAMPLER_CV
    assert rk.PROFIELEN["final"] == fr.SAMPLER_FINAL
    assert rk.PROFIELEN["smoke"] == fr.SAMPLER_SMOKE


def test_modal_script_needs_only_modal_locally_and_uses_the_lock_file():
    src = (ROOT / "scripts/modal_fit.py").read_text()
    top = {n.names[0].name.split(".")[0] for n in ast.parse(src).body if isinstance(n, ast.Import)}
    top |= {n.module.split(".")[0] for n in ast.parse(src).body if isinstance(n, ast.ImportFrom) and n.module}
    assert top <= {"__future__", "io", "json", "os", "tarfile", "pathlib", "modal"}
    assert "requirements-lock.txt" in src and "MODAL_TOKEN" in src
    mod = ast.parse(src)
    prof = next(n for n in mod.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PROFIELEN")
    assert ast.literal_eval(prof.value) == rk.PROFIELEN
