---
description: "Draai de diagnose op een afgeronde MMM-run: convergence, fit, voorspellen op nieuwe data, gezondheid van de baseline, wat de data aan de priors veranderde, en of de toewijzing aan kanalen aannemelijk is."
---

# MMM-model controleren

Draai de volledige diagnose op een afgeronde run.

## Stappen

1. Maak een lijst van afgeronde runs: `ls ./mmm-workspace/runs/ 2>/dev/null || echo "No runs found"`

2. Geen runs: "Draai eerst `/mmm-model-doorrekenen`."

3. Meerdere runs: vraag "Welke run wil je laten controleren? (Geef de run-id, of Enter voor de
   laatste)"

4. Draai de diagnose:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'EOF'
   import sys, pathlib, json, os
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   from mmm_ai.diagnostics import run_diagnostics

   runs_dir = pathlib.Path("./mmm-workspace/runs")
   run_id = "RUN_ID_PLACEHOLDER"  # replace with chosen run-id
   
   if not run_id or run_id == "latest":
       runs = sorted(runs_dir.iterdir()) if runs_dir.exists() else []
       if not runs:
           print("No runs found"); sys.exit(1)
       run_id = runs[-1].name

   model_path = runs_dir / run_id / "model.nc"
   metrics_path = runs_dir / run_id / "metrics.json"

   findings = run_diagnostics(
       run_id=run_id,
       idata_path=str(model_path) if model_path.exists() else None,
       metrics_path=str(metrics_path) if metrics_path.exists() else None,
       base=".",
   )

   tier = findings["summary"]["tier"]
   print(f"\nDiagnostics: {tier}")
   for e in findings["errors"]: print(f"  ❌ {e}")
   for w in findings["warnings"]: print(f"  ⚠️  {w}")
   print(f"\nReport: ./mmm-workspace/runs/{run_id}/diagnostics_report.md")
   EOF
   ```

5. Laat het rapport zien: `cat ./mmm-workspace/runs/<run-id>/diagnostics_report.md`

6. Lees het rapport op volgorde en **stop bij de eerste fout**: een antwoord in een latere stap
   betekent niets als een eerdere stap mislukte.

   | Fout | Wat het betekent | Wat te doen |
   |---|---|---|
   | Divergences | De sampler kon een deel van de posterior niet bereiken, dus de samples zijn scheef | `target_accept` naar 0.95, dan 0.99. Blijven ze, dan is de geometrie het probleem: meestal een kanaal met bijna geen variatie in spend. Groepeer collineaire kanalen of laat constante weg |
   | r-hat > 1.05 | De chains zijn het oneens over waar de posterior ligt | Eerst meer `tune`; kijk daarna met `az.plot_trace` naar de genoemde parameter of er meerdere pieken zijn, wat in een MMM betekent dat twee kanalen van rol kunnen wisselen |
   | Lage ESS | Intervallen voor die parameter zijn onrustig | Meer draws; gaat het om één parameter, controleer dan de schaal van zijn prior |
   | **Negatieve baseline** | Het model beweert dat het bedrijf zonder marketing minder dan niets zou verkopen. **Elk kanaalgetal is opgeblazen** | Voeg de ontbrekende drijver toe (prijs, distributie, trend). Ga niet door naar de toewijzing |
   | Baseline < 30% | Een weggelaten confounder wordt aan media toegeschreven | Meestal prijs of distributie |
   | Baseline > 95% | De trend of het seizoen eet de media op | Maak de lengthscale grover, minder Fourier-modes |
   | Overfit gap > 0.20 | Het model heeft de geschiedenis uit zijn hoofd geleerd | Priors smaller, minder Fourier-modes, collineaire kanalen samenvoegen |
   | Parameters bepaald door de prior | De data heeft ze niet geïdentificeerd | Geen bug, wel een meldplicht. Zeg het, en stel een experiment voor |
   | Eén kanaal > 70% (≥3 kanalen) | Collinearity | Controleer de VIF en de correlatiematrix van de spend |
   | Aandeel media > 60% | De baseline komt tekort | Controleer de controls vóór de kanalen |

7. Bij PASS: "Het model doorstaat de diagnose. Draai `/mmm-model-verbeteren` voor het toernooi,
   of `/mmm-rapporten` voor de rapporten aan stakeholders."

8. Is er geen cross-validation gedraaid, zeg dat dan: een model dat nooit een onbekende week heeft
   hoeven voorspellen, is niet gevalideerd, hoe goed de fit op de trainingsdata ook is.
