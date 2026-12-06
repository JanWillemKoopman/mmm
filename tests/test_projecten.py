"""One MMM project per client: local folders, the active-project symlink and the Supabase bundle."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from mmm_ai import projecten as pj
from mmm_ai.project_scan import scan

ROOT = Path(__file__).resolve().parents[1]


def _gate(d: Path, stap: int, status: str = "passed", note: str = "ok") -> None:
    p = d / "progress.json"
    data = json.loads(p.read_text()) if p.exists() else {"stages": {}}
    data["stages"][str(stap)] = {"status": status, "note": note, "recorded_at": "2026-12-06T10:00:00+00:00"}
    p.write_text(json.dumps(data))


def _run(d: Path, run_id: str) -> None:
    r = d / "runs" / run_id
    r.mkdir(parents=True)
    cs = {"search": {"spend": 1000.123456, "contribution": {"mean": 50.0, "p05": 10.0, "p95": 90.0},
                     "share": {"mean": 0.25}, "roas": {"mean": 0.05, "p05": 0.01, "p95": 0.09},
                     "mroas": {"mean": 0.02, "p05": 0.004, "p95": 0.04}}}
    (r / "results.json").write_text(json.dumps({
        "run_id": run_id, "framework": "pymc-marketing", "target": "leads", "channel_summary": cs,
        "window": {"n_train": 104, "n_holdout": 0}, "series": [1, 2, 3] * 100}))
    (r / "metrics.json").write_text(json.dumps({"sampler_config": {"draws": 1000}}))
    (r / "diagnostics.json").write_text(json.dumps({"verdict": "PASS"}))


def test_slug_is_plain_ascii():
    assert pj.slug("Van den Udenhout") == "van-den-udenhout"
    assert pj.slug("Café Één (test)") == "cafe-een"
    with pytest.raises(ValueError):
        pj.slug("???")


def test_new_project_becomes_active_and_listed(tmp_path):
    pj.nieuw(tmp_path, "Klant A", "demo")
    pj.nieuw(tmp_path, "Klant B")
    ws = tmp_path / pj.WORKSPACE
    assert ws.is_symlink() and pj.actief(tmp_path) == "klant-b"
    rows = {r["slug"]: r for r in pj.lijst(tmp_path)}
    assert set(rows) == {"klant-a", "klant-b"}
    assert rows["klant-b"]["actief"] and not rows["klant-a"]["actief"]
    assert rows["klant-a"]["soort_data"] == "demo"
    assert rows["klant-a"]["volgende_stap"] == 0 and rows["klant-a"]["stappen_klaar"] == 0

    pj.open_project(tmp_path, "klant-a")
    assert pj.actief(tmp_path) == "klant-a"
    (ws / "spec.yaml").write_text("granularity: weekly\n")  # written through the symlink
    assert (tmp_path / pj.PROJECTEN / "klant-a" / "spec.yaml").exists()

    with pytest.raises(SystemExit):
        pj.nieuw(tmp_path, "Klant A")
    with pytest.raises(SystemExit):
        pj.open_project(tmp_path, "bestaat-niet")


def test_progress_counts_passed_and_skipped(tmp_path):
    pj.nieuw(tmp_path, "Klant")
    d = tmp_path / pj.PROJECTEN / "klant"
    for s in range(4):
        _gate(d, s)
    _gate(d, 5, "skipped")
    row = pj.lijst(tmp_path)[0]
    assert row["stappen_klaar"] == 5
    assert row["volgende_stap"] == 4
    assert row["volgende_stap_naam"] == "De data controleren"


def test_migrate_moves_plain_workspace(tmp_path):
    ws = tmp_path / pj.WORKSPACE
    ws.mkdir()
    (ws / "spec.yaml").write_text("granularity: weekly\n")
    assert pj.legacy_workspace(tmp_path)
    with pytest.raises(SystemExit):
        pj.nieuw(tmp_path, "Ander")  # must migrate first, never overwrite the plain folder
    pj.migreer(tmp_path, "Oude Klant", "fictief")
    assert ws.is_symlink() and pj.actief(tmp_path) == "oude-klant"
    assert (tmp_path / pj.PROJECTEN / "oude-klant" / "spec.yaml").exists()
    with pytest.raises(SystemExit):
        pj.migreer(tmp_path, "Nog een")


def test_scan_reads_progress_through_the_symlink(tmp_path):
    pj.nieuw(tmp_path, "Klant")
    _gate(tmp_path / pj.PROJECTEN / "klant", 0)
    res = scan(tmp_path)
    assert res.stages[0].status == "passed"


def test_bundle_is_small_and_sql_is_safely_quoted(tmp_path):
    pj.nieuw(tmp_path, "Klant")
    d = tmp_path / pj.PROJECTEN / "klant"
    _gate(d, 0, note="let op: $tag$ en 'quotes'")
    (d / "spec.yaml").write_text("granularity: weekly\ndata_path: data/x.csv\n")
    _run(d, "run_1")
    _run(d, "run_1_cv_fold1")  # CV folds stay local
    b = pj.bundel(tmp_path)
    assert [r["run_id"] for r in b["runs"]] == ["run_1"]
    run = b["runs"][0]
    assert "series" not in run["resultaten"] and "channel_summary" not in run["resultaten"]
    assert run["kanalen"][0]["besteding"] == 1000.12  # spend: cents, not significant digits
    assert run["kanalen"][0]["roas_p95"] == 0.09
    assert run["oordeel"] == "PASS"
    assert b["dataset"]["bron_bestand"] == "data/x.csv"

    sql = pj.sql_opslaan(b)
    assert sql.startswith("select website_mmm_opslaan($b") and sql.endswith("::jsonb);")
    tag = sql[len("select website_mmm_opslaan("):].split("$")[1]
    body = sql.split(f"${tag}$")[1]
    assert json.loads(body) == json.loads(json.dumps(b, default=str))

    kort = pj.bundel(tmp_path, kort=True)
    assert "runs" not in kort and "spec" not in kort


def test_restore_roundtrip(tmp_path):
    src, dst = tmp_path / "src", tmp_path / "dst"
    src.mkdir(), dst.mkdir()
    pj.nieuw(src, "Klant", "fictief", "proef")
    d = src / pj.PROJECTEN / "klant"
    _gate(d, 0)
    _gate(d, 1)
    (d / "spec.yaml").write_text("granularity: weekly\ndata_path: data/x.csv\n")
    _run(d, "run_1")
    b = json.loads(json.dumps(pj.bundel(src), default=str))  # as it comes back from Supabase

    pj.herstel(dst, b)
    h = dst / pj.PROJECTEN / "klant"
    assert pj.actief(dst) == "klant"
    assert (h / "HERSTELD.md").exists()
    assert pj._stages(h).keys() == {"0", "1"}
    res = json.loads((h / "runs" / "run_1" / "results.json").read_text())
    assert res["channel_summary"]["search"]["roas"] == {"mean": 0.05, "p05": 0.01, "p95": 0.09}
    assert res["channel_summary"]["search"]["contribution"]["p95"] == 90.0
    row = pj.lijst(dst)[0]
    assert row["klant"] == "Klant" and row["stappen_klaar"] == 2
    with pytest.raises(SystemExit):
        pj.herstel(dst, b)


def test_cli_lijst_runs_isolated(tmp_path):
    pj.nieuw(tmp_path, "Klant")
    out = subprocess.run([sys.executable, "-I", str(ROOT / "lib/mmm_ai/projecten.py"), "--base", str(tmp_path),
                          "lijst"], capture_output=True, text=True, check=True).stdout
    assert "Klant (`klant`)" in out and "0 – Het doel bepalen" in out


def test_session_start_hook_lists_projects(tmp_path):
    pj.nieuw(tmp_path, "Klant")
    hook = ROOT / ".claude/hooks/mmm_sessiestart.py"
    out = subprocess.run([sys.executable, "-I", str(hook)], capture_output=True, text=True, check=True,
                         env={"CLAUDE_PROJECT_DIR": str(tmp_path), "PATH": "/usr/bin:/bin"}, input="{}").stdout
    ctx = json.loads(out)["hookSpecificOutput"]
    assert ctx["hookEventName"] == "SessionStart"
    assert "Klant" in ctx["additionalContext"] and pj.SQL_OVERZICHT in ctx["additionalContext"]


def test_status_is_dutch_in_supabase_and_back(tmp_path):
    pj.nieuw(tmp_path, "Klant")
    d = tmp_path / pj.PROJECTEN / "klant"
    _gate(d, 0)
    _gate(d, 5, "skipped")
    b = pj.bundel(tmp_path, kort=True)
    assert {x["stap"]: x["status"] for x in b["stappen"]} == {"0": "akkoord", "5": "overgeslagen"}
    dst = tmp_path / "dst"
    dst.mkdir()
    pj.herstel(dst, json.loads(json.dumps(b)))
    st = pj._stages(dst / pj.PROJECTEN / "klant")
    assert st["0"]["status"] == "passed" and st["5"]["status"] == "skipped"
