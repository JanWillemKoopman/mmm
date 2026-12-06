---
description: Stel externe factoren en controlevariabelen (controls) voor je MMM voor, op basis van branche, regio en patronen in de data.
---

# MMM: controls en externe factoren voorstellen

Maak voorstellen voor controlevariabelen die passen bij je branche en regio.

## Stappen

1. Controleer of `./mmm-workspace/spec.yaml` bestaat. Zo niet: "Draai eerst `/mmm-intakegesprek`."

2. Kijk of `./mmm-workspace/audit/audit.json` bestaat (laad de bevindingen als die er zijn).

3. Draai de controls-engine:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'PYEOF'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   from mmm_ai.spec import load_spec
   from mmm_ai.controls_engine import recommend_controls

   spec = load_spec("./mmm-workspace/spec.yaml")
   
   audit = None
   try:
       with open("./mmm-workspace/audit/audit.json") as f:
           audit = json.load(f)
   except FileNotFoundError:
       pass

   result = recommend_controls(spec, audit_findings=audit, base=".")
   print(f"Generated {result['total_recommendations']} recommendations")
   print(f"Report: ./mmm-workspace/controls/recommendations_report.md")
   PYEOF
   ```

4. Laat het rapport met voorstellen zien: `cat ./mmm-workspace/controls/recommendations_report.md`

5. Vat de belangrijkste voorstellen samen en leg uit:
   - Welke controls het belangrijkst zijn voor deze branche, en waarom
   - Hoe je de controls van het soort "generated_from_date" maakt (geef stukjes Python)
   - Waar externe databronnen te halen zijn (macro-economie, zoektrends)

6. Vraag de gebruiker: "Voor welke van deze controls heb je data, of kun je ze maken? Ik kan je
   nu meteen helpen de controls op basis van de datum te maken."

   Wil de gebruiker hulp bij controls op basis van de datum, geef dan Python-code die ze maakt uit
   de datumkolom in het databestand.

7. Herinner de gebruiker er na de keuze aan:
   > Zet de gekozen controls in `./mmm-workspace/spec.yaml` onder `controls:` en draai daarna
   > opnieuw `/mmm-data-analyseren` om de aangepaste dataset te controleren.
