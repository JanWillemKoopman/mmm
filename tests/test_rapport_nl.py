"""Het Nederlandse rapport moet uit de demo-uitvoer te maken zijn en mag geen hardgecodeerde demo-tekst bevatten."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_rapport_uit_demo_uitvoer(tmp_path):
    uit = tmp_path / "rapport.html"
    r = subprocess.run(
        [sys.executable, "-I", str(ROOT / "scripts/maak_rapport_nl.py"),
         "--werkmap", str(ROOT / "examples/demo-uitvoer"), "--uit", str(uit)],
        capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stderr
    html = uit.read_text(encoding="utf-8")
    for tekst in ("Bruikbaar, met kanttekeningen", "Hoeveel levert elk kanaal op?", "R-hat", "ROAS"):
        assert tekst in html
    # de bekende demo-ROAS wordt teruggevonden
    assert "✓" in html and "✗" not in html


def test_rapport_zonder_bekende_roas_toont_geen_demokolom(tmp_path):
    import shutil
    wm = tmp_path / "werkmap"
    shutil.copytree(ROOT / "examples/demo-uitvoer", wm)
    (wm / "bekende_roas.json").unlink()
    uit = tmp_path / "r.html"
    r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/maak_rapport_nl.py"), "--werkmap", str(wm), "--uit", str(uit)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "Bekend (demodata)" not in uit.read_text(encoding="utf-8")
