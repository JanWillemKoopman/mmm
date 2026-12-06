---
description: "Maak rapporten voor stakeholders voor de beste MMM-run (cmo, cfo, mops, ds of alle), plus het visuele rapport: PNG-grafieken, een interactief HTML-rapport dat op zichzelf werkt en een samenvatting in markdown, over elk gefit framework."
---

# MMM-rapporten voor stakeholders

Maak rapporten voor één of alle doelgroepen.

## Gebruik

`/mmm-rapporten [persona]`, waarbij persona `cmo`, `cfo`, `mops`, `ds` of `all` is (standaard: all).

## Stappen

1. Controleer of `./mmm-workspace/spec.yaml` bestaat.

2. Zoek de beste run uit het leaderboard, of anders de laatste run:
   ```bash
   python3 -c "
   import json, pathlib, sys
   lb = pathlib.Path('./mmm-workspace/leaderboard.json')
   if lb.exists():
       data = json.load(open(lb))
       print(data.get('best_run_id', ''))
   else:
       runs = sorted(pathlib.Path('./mmm-workspace/runs').iterdir()) if pathlib.Path('./mmm-workspace/runs').exists() else []
       print(runs[-1].name if runs else '')
   "
   ```

3. Laad de metrics en de diagnose van de gekozen run.

4. Draai de juiste rapportmakers:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'EOF'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   from mmm_ai.spec import load_spec
   from mmm_ai.reports import (
       generate_cmo_report, generate_cfo_report,
       generate_mops_report, generate_ds_report
   )

   spec = load_spec("./mmm-workspace/spec.yaml")
   run_id = "RUN_ID"  # replace

   # Load available data
   metrics, diagnostics = {}, {}
   run_dir = pathlib.Path(f"./mmm-workspace/runs/{run_id}")
   if (run_dir / "metrics.json").exists():
       metrics = json.load(open(run_dir / "metrics.json"))
   if (run_dir / "diagnostics.json").exists():
       diagnostics = json.load(open(run_dir / "diagnostics.json"))

   persona = "PERSONA"  # replace with cmo/cfo/mops/ds/all

   generated = []
   if persona in ("cmo", "all"):
       generate_cmo_report(spec, run_id, metrics, diagnostics, base=".")
       generated.append("./mmm-workspace/reports/cmo.md")
   if persona in ("cfo", "all"):
       generate_cfo_report(spec, run_id, metrics, diagnostics, base=".")
       generated.append("./mmm-workspace/reports/cfo.md")
   if persona in ("mops", "all"):
       generate_mops_report(spec, run_id, metrics, diagnostics, base=".")
       generated.append("./mmm-workspace/reports/mops.md")
   if persona in ("ds", "all"):
       generate_ds_report(spec, run_id, metrics, diagnostics, base=".")
       generated.append("./mmm-workspace/reports/ds.md")

   for path in generated:
       print(f"Generated: {path}")
   EOF
   ```

5. Bouw het visuele rapport uit elke run met `results.json` (de laatste per framework), met de
   vergelijking erbij als er twee of meer zijn:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'EOF'
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))
   from mmm_ai.results_schema import load_all
   from mmm_ai.compare import compare
   from mmm_ai.charts import build_report

   latest = {}
   for r in load_all("mmm-workspace/runs"):
       latest[r.framework] = r
   results = list(latest.values())
   if not results:
       print("No results.json found. Run /mmm-model-doorrekenen first."); raise SystemExit(1)
   comp = compare(results) if len(results) > 1 else None
   from mmm_ai.budget import load_plans
   run_ids = {r.run_id for r in results}
   plans = [p for p in load_plans(".") if p.run_id in run_ids] or None   # from /mmm-budgetscenarios, if run
   out = build_report(results, comp, base=".", budget_plans=plans)
   print(f"HTML report: {out['html']}")
   print(f"Summary:     {out['markdown']}")
   for group, paths in out["figures"].items():
       print(f"{group}: {len(paths)} charts")
   EOF
   ```
   Het HTML-bestand werkt op zichzelf (geen internet nodig, niets wordt van buiten geladen) en is
   veilig om te mailen. Ontbreekt matplotlib of plotly, draai dan `/mmm-omgeving-inrichten`
   opnieuw (ze zitten in de extra `report`).

6. Laat elk gemaakt rapport zien, of bied aan ze te openen.

**In deze repository (CLAUDE.md, regel 11):** het eindproduct is altijd een Claude-artifact (presentatie: artifacttype Slides; rapport: document- of dashboard-artifact), in ontwerpsysteem Meridian tenzij de gebruiker anders kiest. Geef de link in het antwoord.

7. Leg de belangrijkste bevindingen in gewone taal uit aan de gebruiker, afgestemd op de gevraagde
   doelgroep.
