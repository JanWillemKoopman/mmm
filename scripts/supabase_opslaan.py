"""Data en resultaten naar en van je eigen Supabase-project.

Eerst instellen (docs/supabase.md): SUPABASE_URL, SUPABASE_SERVICE_KEY en eventueel MMM_TABEL_PREFIX.

  .venv-mmm/bin/python -I scripts/supabase_opslaan.py controleer
  .venv-mmm/bin/python -I scripts/supabase_opslaan.py upload-data --csv data/schoon/mijn_data.csv --naam "Mijn bedrijf 2024" [--datumkolom date] [--bewerkingen-bestand bestand.md]
  .venv-mmm/bin/python -I scripts/supabase_opslaan.py laad-data --dataset <id of naam> --uit data/mijn_data.csv
  .venv-mmm/bin/python -I scripts/supabase_opslaan.py sla-run-op --dataset <id of naam> --run <run_id> [--soort eindmodel]
  .venv-mmm/bin/python -I scripts/supabase_opslaan.py sla-rapport-op --run-uuid <uuid> --bestand mmm-workspace/reports/rapport_nl.html
  .venv-mmm/bin/python -I scripts/supabase_opslaan.py lijst
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "lib"))
import pandas as pd  # noqa: E402

from agent_mmm.store import Opslag, SupabaseFout  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--werkmap", default="mmm-workspace")
sub = ap.add_subparsers(dest="cmd", required=True)
sub.add_parser("controleer")
sub.add_parser("lijst")
p = sub.add_parser("upload-data"); p.add_argument("--csv", required=True); p.add_argument("--naam", required=True)
p.add_argument("--bedrijf"); p.add_argument("--datumkolom", default="date"); p.add_argument("--granulariteit", default="weekly")
p.add_argument("--blad", help="bladnaam of nummer bij een Excel-bestand"); p.add_argument("--bewerkingen-bestand", help="tekstbestand met wat er met de data is gedaan")
p = sub.add_parser("laad-data"); p.add_argument("--dataset", required=True); p.add_argument("--uit", required=True)
p.add_argument("--datumkolom", default="date")
p = sub.add_parser("sla-run-op"); p.add_argument("--dataset", required=True); p.add_argument("--run", required=True)
p.add_argument("--soort", default="eindmodel"); p.add_argument("--oordeel")
p = sub.add_parser("sla-rapport-op"); p.add_argument("--run-uuid", required=True); p.add_argument("--bestand", required=True)
p.add_argument("--soort", default="rapport_nl")
a = ap.parse_args()

wm = Path(a.werkmap)
if not wm.is_absolute():
    wm = ROOT / wm
try:
    s = Opslag()
    if a.cmd == "controleer":
        print(s.controleer())
    elif a.cmd == "lijst":
        for d in s.lezen("datasets", sorteer="aangemaakt_op.desc"):
            print(f"{d['id']}  {d['naam']}  ({d.get('bedrijf') or '-'}, {d['granulariteit']})")
            for r in s.lijst_runs(d["id"]):
                print(f"    run {r['run_id']}  [{r['soort']}]  {r['framework']}  oordeel: {r.get('oordeel') or '-'}  uuid {r['id']}")
    elif a.cmd == "upload-data":
        if a.csv.lower().endswith((".xlsx", ".xls")):
            blad = int(a.blad) if a.blad and a.blad.isdigit() else (a.blad or 0)
            df = pd.read_excel(a.csv, sheet_name=blad)
        else:
            df = pd.read_csv(a.csv)
        bew = Path(a.bewerkingen_bestand).read_text(encoding="utf-8") if a.bewerkingen_bestand else None
        ds, over = s.upload_dataset(df, a.naam, a.bedrijf, a.datumkolom, a.granulariteit, Path(a.csv).name, bew)
        print(f"Dataset opgeslagen: {ds} ({len(df)} rijen, {len(df.columns) - 1} kolommen).")
        if over:
            print("Overgeslagen (geen getallen): " + ", ".join(over))
    elif a.cmd == "laad-data":
        df = s.laad_dataset(a.dataset, a.datumkolom)
        Path(a.uit).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(a.uit, index=False)
        print(f"{len(df)} rijen naar {a.uit} geschreven.")
    elif a.cmd == "sla-run-op":
        ds = s.zoek_dataset(a.dataset)
        uuid = s.sla_run_op(wm / "runs" / a.run, ds["id"], a.soort, a.oordeel)
        print(f"Run opgeslagen: {uuid}")
    elif a.cmd == "sla-rapport-op":
        s.sla_rapport_op(a.run_uuid, a.soort, a.bestand)
        print("Rapport opgeslagen.")
except SupabaseFout as e:
    sys.exit(f"Fout: {e}")
