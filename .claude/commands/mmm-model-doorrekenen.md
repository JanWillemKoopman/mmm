---
description: Fit het MMM met pymc-marketing en, als je wilt, Google Meridian (in een eigen omgeving). Elk framework gebruikt dezelfde trainingsperiode en holdout, en schrijft een results.json die voor elk framework hetzelfde is, voor /mmm-modellen-vergelijken, grafieken en budgetscenario's.
---

# MMM doorrekenen (fit)

Draai de hele fit-pipeline: bouwen → prior predictive check → kalibratie met lift tests → MCMC →
posterior predictive → opslaan.

## Stappen

1. Controleer of `./mmm-workspace/spec.yaml` en `./mmm-workspace/priors/model_config.json` bestaan.

2. Vraag welke frameworks je fit: **pymc-marketing** (standaard), **Meridian**, of **beide** (nodig
   voor `/mmm-modellen-vergelijken`). Meridian heeft `.venv-meridian` nodig
   (`/mmm-omgeving-inrichten`, profiel `meridian`). Elk framework houdt dezelfde laatste periodes
   apart (`holdout="auto"`, ongeveer een kwartaal, of de datums in `spec.validation`), zodat hun
   voorspelfouten te vergelijken zijn.

3. Vraag de gebruiker: "Welk sampling-profiel? `quick` (500 draws / 1000 tune / 4 chains) om te
   verkennen, of `final` (2000 / 3000 / 4 bij target_accept 0.97) voor alles waarmee budget gaat
   verschuiven. Standaard: quick."

3b. **Controleer eerst de rekenkracht** (altijd, vóór elke fit; alleen-lezen, duurt een seconde):
   ```bash
   python3 -I lib/mmm_ai/rekenkracht.py check --profiel PROFILE --runs N
   ```
   (`--runs` = hoeveel fits achter elkaar, bijvoorbeeld varianten x CV-folds.) Handel naar het
   oordeel:
   - `hier` → draai het zoals hieronder.
   - `achtergrond` → draai het op de achtergrond (het duurt langer dan een commando op de
     voorgrond mag draaien) en zeg de gebruiker vooraf in één zin hoeveel minuten het duurt.
   - `modal` → start het hier niet. Zeg de gebruiker duidelijk, in gewone woorden, dat deze sessie
     te weinig rekenkracht heeft voor dit model en waarom (tijd, geheugen of schijf), en raad
     Modal aan: eenmalig `/mmm-modal-inrichten`, daarna
     `uvx --from modal modal run scripts/modal_fit.py --profiel PROFILE`. Noem in één zin de
     alternatieven (een lichter profiel, minder runs, minder regio's). Is Modal al ingericht
     (`projecten.py instellingen` toont `modal_ingericht_op`), ga dan na akkoord van de gebruiker
     direct naar de Modal-run.

4. Draai de fit met pymc-marketing:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'EOF'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   import logging
   logging.basicConfig(level=logging.INFO)

   from mmm_ai.spec import load_spec
   from mmm_ai.fit_runner import run_fit, SAMPLER_QUICK, SAMPLER_FINAL

   spec = load_spec("./mmm-workspace/spec.yaml")

   mode = "QUICK_OR_FINAL"  # replace with user choice
   sampler = SAMPLER_FINAL if mode == "final" else SAMPLER_QUICK

   with open("./mmm-workspace/priors/model_config.json") as f:
       priors = json.load(f)

   metrics = run_fit(spec, priors=priors, sampler_config=sampler, base=".", holdout="auto")

   print(f"\nRun complete: {metrics['run_id']}")
   print(f"In-sample R2: {metrics.get('r2_insample')} "
         f"(per posterior-predictive draw, so it includes observation noise)")
   ppc = metrics.get("prior_pc", {})
   if ppc.get("coverage_90") is not None:
       print(f"Prior predictive 90% coverage: {ppc['coverage_90']}")
       for note in ppc.get("notes", []):
           print(f"  ! {note}")
   cal = metrics.get("calibration", {})
   print("Calibration: " + (
       f"{cal.get('n_tests')} lift test(s) on {cal.get('channels')}"
       if cal.get("applied") else f"none — {cal.get('reason','')}"))
   print(f"Model: {metrics.get('model_path')}")
   hf = metrics.get("holdout_fit") or {}
   if hf.get("mape_holdout") is not None:
       print(f"Holdout MAPE ({metrics['holdout_periods']} periods): {hf['mape_holdout']:.1%}")
   print(f"Results: {metrics.get('results_path') or metrics.get('results_error')}")
   EOF
   ```
   Vervang `QUICK_OR_FINAL` door de keuze van de gebruiker.

5. Is Meridian gekozen, draai het dan als apart proces in een eigen omgeving. Vertaal het profiel:
   quick → `--chains 4 --adapt 500 --burnin 500 --keep 500`; final → `--keep 1000` met
   `--adapt 1000 --burnin 1000`.
   ```bash
   MER="${MMM_MERIDIAN_PYTHON:-.venv-meridian/bin/python}"
   [ -x "$MER" ] || { echo "No Meridian environment. Run /mmm-omgeving-inrichten with profile meridian."; exit 1; }
   RUN_ID="$(date +%Y-%m-%dT%H-%M)_meridian"
   TF_CPP_MIN_LOG_LEVEL=3 "$MER" -P "$(git rev-parse --show-toplevel)/lib/mmm_ai/meridian_runner.py" \
       --spec mmm-workspace/spec.yaml --run-id "$RUN_ID" --holdout auto \
       --chains 4 --adapt 500 --burnin 500 --keep 500
   ```
   Meridian draait met zijn standaard ROI-priors; zeg dat als je de getallen ervan laat zien.

6. Als de fit klaar is:
   - Lees `./mmm-workspace/runs/<run-id>/metrics.json` en laat het zien
   - Draai automatisch `/mmm-model-controleren` (of zeg de gebruiker dat te doen)

7. Mislukt de fit of geeft hij waarschuwingen:
   - **Divergences** → verhoog `target_accept`; blijven ze, dan is de geometrie het probleem,
     meestal een kanaal met bijna geen variatie in spend. Dat los je op in de specificatie.
   - **Lage ESS** → meer draws.
   - **Afgebroken, geheugen vol of tijd op** → laat het indelen:
     `python3 -I lib/mmm_ai/rekenkracht.py na-fout --exit-code CODE --log LOGFILE`.
     Zegt het `"modal": true`, raad Modal dan aan precies zoals in stap 3b; anders is het geen
     probleem van rekenkracht en helpt Modal niet.
   - **`ValueError: cannot write NetCDF files`** → `pip install h5netcdf`. Het model is goed
     gefit; alleen het opslaan mislukte.

8. Meld de uitkomst van de prior predictive check, ook als de fit slaagt. Een dekking onder
   ongeveer 0.8 betekent dat de priors weinig kans geven aan wat er echt gebeurde; een band die
   meer dan ongeveer 10x zo breed is als de data, betekent dat ze zo vaag zijn dat de sampler zijn
   tijd verspilt.
