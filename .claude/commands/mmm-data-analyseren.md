---
description: Draai de controle op datakwaliteit (audit) op de dataset uit spec.yaml en maak er een verbeterplan op volgorde van belang van (nu oplossen + de dataverzameling voortaan verbeteren), plus ideeën om de dataset beter te benutten. Schrijft naar ./mmm-workspace/audit/.
---

# MMM: data-audit en verbeterplan

## Stappen

1. Controleer of `./mmm-workspace/spec.yaml` bestaat. Zo niet: "Draai eerst `/mmm-intakegesprek`
   om de spec van het project te maken."

2. Draai de audit en de adviseur:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'PYEOF'
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   from mmm_ai.spec import load_spec
   from mmm_ai.utils.io import load_data
   from mmm_ai.data_audit import run_audit
   from mmm_ai.data_advisor import run_advisor

   spec = load_spec("./mmm-workspace/spec.yaml")
   df = load_data(spec.data_path)
   findings = run_audit(spec, base=".", df=df)
   tips = run_advisor(spec, findings, df=df, base=".")

   s = findings["summary"]
   print(f"Data Quality Tier: {s['data_quality_tier']}")
   print(f"Rows: {s['rows']} | Channels: {s['channels']} | "
         f"Errors: {s['total_errors']} | Warnings: {s['total_warnings']}")
   print("\nScorecard:")
   for area, status in tips.scorecard.items():
       print(f"  {area:32s} {status}")
   print(f"\nTips: {len(tips.tips)} | Opportunities: {len(tips.opportunities)}")
   print("Reports: mmm-workspace/audit/audit_report.md, mmm-workspace/audit/data_quality_tips.md")
   PYEOF
   ```

3. Lees beide rapporten. Leg ze in deze volgorde voor:
   - **Oordeel en blokkerende problemen** uit `audit_report.md`.
   - **De 3 tot 5 belangrijkste tips** uit `data_quality_tips.md`, kritieke eerst. Geef bij elke
     tip het bewijs, de oplossing voor dit model en de verandering in de dataverzameling.
   - **Deze dataset beter benutten**: ongebruikte kolommen, detail per regio, bereikcijfers.
   - Bied de **checklist voor de dataverzameling** aan als iets wat de gebruiker kan doorgeven aan
     wie de databronnen beheert.

4. Adviseer over de volgende stappen:
   - **FAIL** → wat moet worden opgelost vóór het modelleren. Bied `/mmm-data-voorbereiden` aan
     voor de oplossingen die mechanisch zijn; de rest heeft de eigenaar van de data nodig.
   - **WARN** → welke waarschuwingen worden opgevangen door controls of priors, en welke beperken
     wat het model kan beweren.
   - **PASS** → "De data ziet er goed uit: draai hierna `/mmm-stuurvariabelen-voorstellen`."

Pas de data of de spec niet aan op basis van een tip zonder akkoord van de gebruiker. Tips over
geo-panels, ongebruikte kolommen en andere KPI's veranderen de reikwijdte van het model;
bespreek ze.
