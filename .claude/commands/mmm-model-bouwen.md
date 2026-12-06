---
description: Zet spec.yaml plus de voorgestelde priors om naar het gekozen framework, controleer de opbouw van het model, en meld alles wat het framework niet kan uitdrukken.
---

# MMM bouwen

Bouw de instelling van het MMM uit je spec en priors.

## Stappen

1. Controleer of `./mmm-workspace/spec.yaml` bestaat.
2. Controleer of `./mmm-workspace/priors/model_config.json` bestaat. Zo niet: "Draai eerst `/mmm-priors-voorstellen`."
3. Zet de spec om naar het framework en controleer de opbouw:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'PYEOF'
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   from mmm_ai.spec import load_spec
   from mmm_ai.model_factory import compile_spec

   spec = load_spec("./mmm-workspace/spec.yaml")
   with open("./mmm-workspace/priors/model_config.json") as f:
       priors = json.load(f)

   result = compile_spec(spec, priors=priors)

   print(f"Framework: {result.framework} ({result.capability.value})")
   print(f"Channels:  {spec.channel_columns()}")
   print(f"Controls:  {spec.control_columns() or 'none'}")
   print(f"Structure: {result.structure}")

   # Anything the target framework cannot express MUST reach the user. A spec
   # feature that vanishes silently is how a model ends up not meaning what its
   # author thinks it means.
   for u in result.unsupported:
       print(f"  NOT SUPPORTED: {u}")
   for w in result.warnings:
       print(f"  NOTE: {w}")

   if result.model is not None:
       print("Model object constructed successfully.")
   else:
       out = pathlib.Path("./mmm-workspace/model_code")
       out.mkdir(parents=True, exist_ok=True)
       ext = "R" if result.framework == "robyn" else "py"
       path = out / f"model.{ext}"
       path.write_text(result.code)
       print(f"Generated {result.framework} code at {path}")
       print(f"Data contract: {json.dumps(result.data_contract, indent=2, default=str)}")
   PYEOF
   ```

4. Is het framework pymc-marketing, zeg dan tegen de gebruiker:
   > De opbouw van het model is gecontroleerd. Draai `/mmm-model-doorrekenen` voor de prior
   > predictive check en de fit.

   Bij Meridian of Robyn maakt mmm-ai code in plaats van zelf te fitten: wijs de gebruiker op het
   gemaakte bestand en het datacontract, en zeg welke omgeving nodig is (Meridian vraagt
   TensorFlow, Robyn vraagt R).

5. Leg de keuzes in de opbouw uit, en wat ze kosten:
   - Welke adstock en saturation zijn gekozen, en waarom (delayed adstock voor offline media
     waarvan het effect na de uitzending piekt; geometric voor digitale media die direct werken).
   - De gedeelde `l_max`, gezet op het kanaal dat de langste nodig heeft, zodat geen carryover
     wordt afgekapt.
   - De Fourier-orde, en dat seizoen en media om dezelfde variatie concurreren.
   - Alles in `result.unsupported`: herhaal het hier, laat het niet voorbij scrollen.
