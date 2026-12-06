"""Rendert supabase/mmm_tabellen.sql.tmpl met een voorvoegsel.

Gebruik: .venv-mmm/bin/python -I scripts/supabase_sql.py --prefix mmm_ [--uit bestand.sql]
Zonder --uit schrijft het naar stdout. Plak de uitvoer in de SQL-editor van je eigen Supabase-project.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--prefix", default="mmm_")
ap.add_argument("--uit")
a = ap.parse_args()
if not re.fullmatch(r"[a-z][a-z0-9_]{0,30}_", a.prefix):
    sys.exit("Het voorvoegsel moet beginnen met een letter, alleen kleine letters, cijfers en _ bevatten, en eindigen op _ (bijvoorbeeld mmm_).")
sql = (ROOT / "supabase/mmm_tabellen.sql.tmpl").read_text(encoding="utf-8").replace("__P__", a.prefix)
if a.uit:
    Path(a.uit).parent.mkdir(parents=True, exist_ok=True)
    Path(a.uit).write_text(sql, encoding="utf-8")
    print(a.uit)
else:
    print(sql)
