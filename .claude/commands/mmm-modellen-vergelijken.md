---
description: "Vergelijk gefitte modellen uit verschillende frameworks (pymc-marketing, Meridian) op dezelfde holdout: voorspelfout, convergence, intervallen van ROAS en bijdrage per kanaal, waar de frameworks het eens en oneens zijn, en welk model (als er een is) geschikt is voor beslissingen."
---

# MMM-modellen vergelijken

Dit vraagt twee of meer runs met `results.json` vanuit dezelfde spec en holdout
(`/mmm-model-doorrekenen` met "beide"). Het doel is geen winnaar op R². Waar frameworks het
oneens zijn, kan de data het kanaal niet vastpinnen; waar ze het eens zijn met smalle
intervallen, is het getal robuust.

## Stappen

1. Maak een lijst van runs met uitkomsten: `ls mmm-workspace/runs/*/results.json`. Zijn het er
   minder dan twee, bied dan `/mmm-model-doorrekenen` met beide frameworks aan. Vraag welke runs
   je vergelijkt als er meer dan twee per framework zijn (standaard: de laatste van elk).

2. Draai de vergelijking:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'PYEOF'
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))
   from mmm_ai.results_schema import load_all
   from mmm_ai.compare import run_comparison

   results = load_all("mmm-workspace/runs")
   RUN_IDS = None   # replace with a list of run ids to restrict, e.g. ["..._pymc", "..._meridian"]
   if RUN_IDS:
       results = [r for r in results if r.run_id in RUN_IDS]
   else:  # latest per framework
       latest = {}
       for r in results:
           latest[r.framework] = r
       results = list(latest.values())
   c, md = run_comparison(results, base=".")
   print(f"Compared: {[m['label'] for m in c['models']]}")
   print(f"Recommendation: {c['recommendation']['model'] or 'none'} — {c['recommendation']['reason']}")
   for f in c["findings"]:
       print(f"- [{f['kind']}] {f['finding']}")
   print(f"Report: {md}")
   PYEOF
   ```

3. Leg `mmm-workspace/comparison/comparison.md` in deze volgorde voor:
   - **Blokkerende bevindingen en bevindingen over vertrouwen eerst.** Een model dat niet is
     geconvergeerd, is geen bewijs.
   - **Kwaliteit van de voorspelling.** Minder dan 2 punten verschil in MAPE is gelijkspel; zeg
     dat in plaats van te kiezen.
   - **Per kanaal:** robuust (eens, smal), onzeker (eens, breed), oneens. Bied bij elk
     meningsverschil `/mmm-testplan` aan; het budget van dat kanaal moet niet veel verschuiven
     op alleen modelbewijs.
   - **Aandeel van de baseline.** Een groot verschil tussen modellen betekent dat de verdeling
     tussen media en baseline niet is geïdentificeerd; ga terug naar de controls (stap 6) voordat
     je kanaalgetallen vertrouwt.
   - **Voorbehoud over priors.** Meridian gebruikt zijn standaard ROI-priors; een deel van elk
     verschil komt door de priors.

4. Leg de uitkomst vast als deel van stap 10 (valideren en vergelijken) in `/mmm-starten`.
