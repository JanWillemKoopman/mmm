"""Opslag in Supabase: getest met een nepverbinding (geen netwerk)."""
import json

import numpy as np
import pandas as pd
import pytest

from agent_mmm.store import Opslag, SupabaseFout, schoon


class NepHttp:
    """Neemt verzoeken op en geeft ingestelde antwoorden terug."""

    def __init__(self, antwoorden=None):
        self.verzoeken = []
        self.antwoorden = list(antwoorden or [])

    def __call__(self, methode, url, headers, body):
        self.verzoeken.append((methode, url, headers, json.loads(body) if body else None))
        if self.antwoorden:
            status, data = self.antwoorden.pop(0)
            return status, json.dumps(data).encode()
        return 201, b""


def opslag(http):
    return Opslag(url="https://x.supabase.co", sleutel="geheim", prefix="t_", http=http)


def test_zonder_sleutel_duidelijke_fout(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_KEY", raising=False)
    with pytest.raises(SupabaseFout, match="niet ingesteld"):
        Opslag()


def test_schoon_maakt_nan_null():
    assert schoon({"a": float("nan"), "b": [1.0, float("inf")]}) == {"a": None, "b": [1.0, None]}


def test_upload_dataset_lang_formaat_en_overslaan():
    df = pd.DataFrame({"date": ["2024-01-01", "2024-01-08"], "y": [1.0, 2.0], "spend": [np.nan, 5.0], "tekst": ["a", "b"]})
    http = NepHttp([(201, [{"id": "ds-1"}])])
    ds, overgeslagen = opslag(http).upload_dataset(df, "demo", datumkolom="date")
    assert ds == "ds-1" and overgeslagen == ["tekst"]
    _, url, headers, body = http.verzoeken[1]
    assert url.startswith("https://x.supabase.co/rest/v1/t_datapunten?on_conflict=dataset_id,periode,kolom")
    assert len(body) == 4  # 2 kolommen x 2 weken
    assert {"dataset_id": "ds-1", "periode": "2024-01-01", "kolom": "spend", "waarde": None} in body
    assert headers["Authorization"] == "Bearer geheim" and "merge-duplicates" in headers["Prefer"]


def test_upload_geeft_fout_bij_onleesbare_datum():
    df = pd.DataFrame({"date": ["geen datum"], "y": [1.0]})
    with pytest.raises(SupabaseFout, match="geen leesbare datum"):
        opslag(NepHttp()).upload_dataset(df, "x")


def test_laad_dataset_pivot_naar_breed():
    ds = [{"id": "ds-1", "naam": "demo", "aangemaakt_op": "2026-01-01"}]
    punten = [
        {"periode": "2024-01-01", "kolom": "y", "waarde": 1.0}, {"periode": "2024-01-01", "kolom": "spend", "waarde": 3.0},
        {"periode": "2024-01-08", "kolom": "y", "waarde": 2.0}, {"periode": "2024-01-08", "kolom": "spend", "waarde": None},
    ]
    df = opslag(NepHttp([(200, ds), (200, punten)])).laad_dataset("ds-1")
    assert list(df.columns) == ["date", "spend", "y"] and len(df) == 2
    assert pd.isna(df.loc[1, "spend"]) and df.loc[0, "y"] == 1.0


def test_sla_run_op_schrijft_run_en_kanalen(tmp_path):
    run = tmp_path / "run1"
    run.mkdir()
    (run / "results.json").write_text(json.dumps({
        "run_id": "run1", "framework": "pymc-marketing",
        "channel_summary": {"tv": {"spend": 10.0, "share": {"mean": 0.3}, "roas": {"mean": 2.0, "p05": 1.5, "p95": 2.5},
                                   "mroas": {"mean": 1.0, "p05": 0.8, "p95": 1.2}}},
    }))
    http = NepHttp([(201, [{"id": "run-uuid"}])])
    uuid = opslag(http).sla_run_op(run, "ds-1", oordeel="oranje")
    assert uuid == "run-uuid"
    methoden = [v[0] for v in http.verzoeken]
    assert methoden == ["POST", "DELETE", "POST"]
    kanaal = http.verzoeken[2][3][0]
    assert kanaal["kanaal"] == "tv" and kanaal["roas_p05"] == 1.5 and kanaal["run_uuid"] == "run-uuid"
    assert "run_uuid=eq.run-uuid" in http.verzoeken[1][1]


def test_verwijderen_zonder_filter_mag_niet():
    with pytest.raises(SupabaseFout):
        opslag(NepHttp()).verwijderen("runs", {})


def test_ontbrekende_tabel_geeft_uitleg():
    http = NepHttp([(404, {"code": "PGRST205", "message": "Could not find the table"})])
    with pytest.raises(SupabaseFout, match="supabase_sql.py"):
        opslag(http).controleer()


def test_afgewezen_sleutel_geeft_uitleg():
    with pytest.raises(SupabaseFout, match="service-role"):
        opslag(NepHttp([(401, {"message": "Invalid API key"})])).controleer()


def test_upload_slaat_bewerkingen_op():
    df = pd.DataFrame({"date": ["2024-01-01"], "y": [1.0]})
    http = NepHttp([(201, [{"id": "ds-1"}])])
    opslag(http).upload_dataset(df, "demo", bewerkingen="Kolom X hernoemd; 2 gaten met nul opgevuld.")
    assert http.verzoeken[0][3][0]["bewerkingen"].startswith("Kolom X hernoemd")


def test_uploadmappen_staan_in_gitignore():
    """Bedrijfsdata die in data/raw of data/schoon belandt, mag nooit in git komen."""
    import subprocess
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    for pad in ("data/raw/klant.xlsx", "data/schoon/klant.csv", "mmm-workspace/spec.yaml"):
        r = subprocess.run(["git", "check-ignore", "-q", pad], cwd=root)
        assert r.returncode == 0, f"{pad} wordt niet genegeerd door git"


def test_excel_wordt_gelezen(tmp_path):
    f = tmp_path / "x.xlsx"
    pd.DataFrame({"date": ["2024-01-01"], "y": [1.0]}).to_excel(f, index=False)
    assert pd.read_excel(f).shape == (1, 2)
