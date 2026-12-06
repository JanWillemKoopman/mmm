---
description: "Budgetscenario's met een ladder van vangrails: hetzelfde budget geoptimaliseerd bij kleine (±10%), gemiddelde (±25%), grote (±50%) en agressieve (0–2×) stappen, bij meerdere totaalbudgetten, met onzekerheid, een efficiency frontier, overeenstemming tussen frameworks en een advies dat uitlegt wat kleine en grotere aanpassingen opleveren."
---

# MMM-budgetscenario's

Geef nooit één "optimale" verdeling af. Laat zien wat elk niveau van ambitie oplevert en wat het
riskeert, en adviseer er dan één, met de reden.

## Stappen

1. Dit vraagt `results.json` uit `/mmm-model-doorrekenen` (en liefst ook `/mmm-modellen-vergelijken`).
   Is het model niet geconvergeerd, zeg dan eerst dat elk scenario alleen een indicatie is.

2. Vraag de gebruiker (bied de standaardwaarden aan, accepteer "standaard"):
   - **Budgetniveaus**: standaard −20%, −10%, gelijk, +10%, +20%.
   - **Vangrails**: standaardladder: klein ±10%, gemiddeld ±25%, groot ±50%, agressief 0–2×.
     Bied eigen niveaus aan als er echte beperkingen zijn (bijvoorbeeld "niets mag meer dan 15%
     verschuiven").
   - **Vastgezette kanalen**: toegezegde spend die niet kan schuiven (bijvoorbeeld een tv-upfront),
     en eventuele minimum- en maximumbedragen per kanaal.
   - **Betwiste kanalen** (frameworks zijn het oneens) worden op elk niveau op ±10% gehouden.
     Laat ze alleen los als de gebruiker daar uitdrukkelijk om vraagt.

3. Draai de scenario's. Vul de lijsten en dicts in uit stap 2, of laat de standaard staan:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'EOF'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))
   from mmm_ai.results_schema import load_all
   from mmm_ai.compare import compare
   from mmm_ai.budget import run_budget, GUARDRAILS, BUDGET_FACTORS, Guardrail

   BUDGET = BUDGET_FACTORS            # e.g. (0.85, 1.0, 1.15)
   LADDER = GUARDRAILS                # e.g. (Guardrail("tight", "Tight (±15%)", 0.85, 1.15),) + GUARDRAILS
   LOCKED = {}                        # e.g. {"spend_tv": 1200000}  (amount over the training window)
   BOUNDS = {}                        # e.g. {"spend_search": (400000, 600000)}
   RELEASE_DISPUTED = False

   latest = {}
   for r in load_all("mmm-workspace/runs"):
       latest[r.framework] = r
   results = list(latest.values())
   if not results:
       print("No results.json found. Run /mmm-model-doorrekenen first."); raise SystemExit(1)
   comp = compare(results) if len(results) > 1 else None
   out = run_budget(results, comp, base=".", budget_factors=tuple(BUDGET), guardrails=tuple(LADDER),
                    locked=LOCKED, custom_bounds=BOUNDS, release_disputed=RELEASE_DISPUTED)
   for p in out["plans"]:
       print(f"\n== {p.framework} ({p.run_id})")
       for f, rec in p.recommendations.items():
           print(f"  budget {float(f) - 1:+.0%}: {rec['summary']}")
       for n in p.notes:
           print(f"  note: {n}")
   print(json.dumps(out["written"], indent=1))
   EOF
   ```

4. Breng het als een gesprek, niet als een gedumpte tabel:
   - **De ladder bij het huidige budget**, kleinste eerst: "Kleine aanpassingen (±10%) leveren
     +X (+a%) op met P% zekerheid; gemiddelde leveren +Y; grote leveren +Z, maar leunen meer op
     de curves." Gebruik `guardrail_ladder.png` en `allocation_by_guardrail.png`.
   - **Het advies en waarom het stopt waar het stopt** (zekerheidsdrempel, afnemende meeropbrengst,
     extrapolatie), met de redenen uit het rapport.
   - **Wat verschuift:** welke kanalen omhoog en omlaag gaan op het aangeraden niveau.
   - **Budgetniveaus:** bij bezuinigen en verhogen, wat herverdelen oplevert tegenover de huidige
     mix opschalen, en de marginale opbrengst van extra budget (`efficiency_frontier.png`).
   - **Overeenstemming:** zijn beide frameworks gedraaid, gebruik dan `agreement.md`: handel bij
     kanalen waar ze het eens zijn, wacht en test waar ze botsen.
   - **Voorbehouden:** geen convergence, betwiste kanalen die zijn vastgehouden, kanalen die niet
     zijn geoptimaliseerd, en dat de bedragen over de trainingsperiode gaan.

5. Bied de volgende stappen aan: `/mmm-testplan` voor kanalen waar het advies leunt op
   extrapolatie of onenigheid, en `/mmm-rapporten` om de scenario's in het HTML-rapport te zetten.
