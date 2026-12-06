---
description: Maak voorstellen voor de Bayesiaanse priors van alle kanalen in je MMM. Levert model_config.json en een auditrapport van de priors.
---

# MMM-priors voorstellen

Maak per kanaal voorstellen voor de Bayesiaanse priors met de prior-engine.

## Stappen

1. Controleer of `./mmm-workspace/spec.yaml` bestaat. Zo niet: "Draai eerst `/mmm-intakegesprek`."

2. Draai de prior-engine:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'PYEOF'
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   from mmm_ai.spec import load_spec
   from mmm_ai.prior_engine import recommend_priors

   spec = load_spec("./mmm-workspace/spec.yaml")
   result = recommend_priors(spec, base=".")

   print(f"Generated priors for {result['n_channels']} channels")
   if result['warnings']:
       print("Warnings:")
       for w in result['warnings']:
           print(f"  {w}")
   print("Report: ./mmm-workspace/priors/prior_audit_report.md")
   print("Model config: ./mmm-workspace/priors/model_config.json")
   PYEOF
   ```

3. Laat het auditrapport van de priors zien: `cat ./mmm-workspace/priors/prior_audit_report.md`

4. Loop de priors per kanaal door met de gebruiker:
   - Leg uit waarom elk kanaal in zijn soort is ingedeeld
   - Wijs op kanalen met weinig data die bredere priors hebben gekregen
   - Loop het advies voor de adstock door
   - Bevestig wat de prior predictive check moet laten zien

5. Vraag: "Klopt de indeling van een kanaal ergens niet? Is `spend_fb` bijvoorbeeld als
   'social' ingedeeld terwijl je het als 'meta' wilt behandelen, dan passen we channel_type aan
   in spec.yaml."

6. Zijn er correcties nodig, help de gebruiker dan `spec.yaml` channels[] aan te passen en draai
   opnieuw.

7. Na bevestiging:
   > De priors staan in `./mmm-workspace/priors/model_config.json`
   >
   > **Volgende stap**: draai `/mmm-model-bouwen` om het model op te bouwen, en daarna
   > `/mmm-model-doorrekenen` voor de prior predictive check en de fit.
