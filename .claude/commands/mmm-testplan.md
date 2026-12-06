---
description: "Maak de roadmap van experimenten: welke incrementaliteitstests je draait, in welke volgorde, of elke test genoeg power heeft, welke uitkomst je verwacht, hoe je hem uitvoert en hoe hij terugvloeit in het model."
---

# MMM-testplan

Een MMM zonder experiment is een redenering uit correlatie. Dit maakt het plan dat dat oplost.

**Een test met te weinig power is erger dan geen test**: hij geeft een nulresultaat, dat wordt
gelezen als "het kanaal doet niets", en budget verschuift op bewijs dat er nooit was.

## Stappen

1. Stel vast wat er beschikbaar is:
   * Hoeveel regio's kunnen apart worden ingekocht en gerapporteerd?
   * Welke kanalen kunnen per regio worden uitgezet, en welke zijn alleen landelijk?
   * Hoeveel omzet wil het bedrijf op het spel zetten, en wie tekent daarvoor?
   * Welke periodes in de kalender zijn verboden terrein? Dat beperkt de roadmap meestal meer
     dan de statistiek.

2. Meet de ruis uit de data, neem hem niet aan:

   ```bash
   PLUGIN_ROOT="$(git rev-parse --show-toplevel)"
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$PLUGIN_ROOT" <<'PY'
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))
   import pandas as pd
   from mmm_ai.experiments import estimate_geo_cv, estimate_pre_period_correlation

   panel = pd.read_csv("mmm-workspace/prepared/dataset.csv")          # <-- edit
   cv  = estimate_geo_cv(panel, geo_column="geo", target_column="revenue")
   rho = estimate_pre_period_correlation(panel, geo_column="geo",
                                         target_column="revenue", date_column="date")
   print(f"cross-geo CV: {cv:.3f}")
   print(f"pre/post correlation: {rho:.3f}")
   PY
   ```

   `rho` is de belangrijkste invoer voor de power van een geotest; bij rho = 0.9 halveert hij het
   aantoonbare effect ruimschoots. Meet hem.

3. Bouw de roadmap:

   ```bash
   PLUGIN_ROOT="$(git rev-parse --show-toplevel)"
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$PLUGIN_ROOT" <<'PY'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))
   from mmm_ai.experiments import ChannelTestCandidate, build_roadmap, render_roadmap

   candidates = [                                                     # <-- from the fitted model
       ChannelTestCandidate("search_brand", spend=900_000, contribution_share=0.12,
                            roas_point=8.2, roas_ci_low=3.0, roas_ci_high=14.0,
                            always_on=True, geo_testable=True),
       ChannelTestCandidate("tv", spend=2_400_000, contribution_share=0.09,
                            roas_point=1.4, roas_ci_low=0.6, roas_ci_high=2.6,
                            geo_testable=False),
   ]

   roadmap = build_roadmap(candidates, n_geos_available=40, geo_cv=0.35,
                           pre_period_correlation=0.92, duration_periods=8,
                           pre_period_periods=12)

   out = pathlib.Path("mmm-workspace/experiments"); out.mkdir(parents=True, exist_ok=True)
   (out / "roadmap.md").write_text(render_roadmap(roadmap), encoding="utf-8")
   (out / "roadmap.json").write_text(json.dumps(roadmap.to_dict(), indent=2), encoding="utf-8")

   print(f"{len(roadmap.viable_plans)}/{len(roadmap.plans)} viable; "
         f"revenue at risk {roadmap.total_spend_at_risk:,.0f}")
   for p in roadmap.plans:
       pw = p.power
       exp = f"{pw.expected_lift_relative:.1%}" if pw.expected_lift_relative is not None else "n/a"
       print(f"  {p.rank}. {p.channel:22s} {p.design:14s} mde={pw.mde_relative:6.1%} "
             f"expected={exp:>6s} {'OK' if p.viable else 'BLOCKED'}")
   for w in roadmap.warnings:  print("WARN:", w)
   for q in roadmap.questions: print("Q   :", q)
   PY
   ```

   Is er nog geen model gefit, laat `contribution_share` dan leeg. De roadmap zegt dan dat er
   geen vooraf vastgelegde verwachting is, in plaats van er een te verzinnen.

4. Loop `mmm-workspace/experiments/roadmap.md` test voor test door met de gebruiker:
   * wat hij kan aantonen, tegenover wat we verwachten dat hij laat zien,
   * welke uitkomst ons van mening zou doen veranderen, in beide richtingen,
   * hoeveel omzet op het spel staat,
   * hoe hij wordt uitgevoerd, en wat hem ongeldig zou maken.

5. Leg bij geblokkeerde tests de opties concreet voor: meer regio's, een langere periode, een
   groter holdout-aandeel, of een betere covariaat uit de voorperiode. Zeg welke hier het
   goedkoopst is.

6. Spreek de eerste test af, met eigenaar en periode. **Schrijf de verwachte uitkomst op voordat
   hij draait**: een test zonder voorspelling kan niet verrassen, en leert dus niets.

7. Komt de uitkomst binnen, voer hem dan in als kalibratie-constraint
   (`add_lift_test_measurements`, ROI-priors in Meridian, `calibration_input` in Robyn), fit
   opnieuw, en controleer dat het kanaal richting de test is bewogen, en dat de andere kanalen het
   verschil niet stil hebben opgevangen.

Laad `mmm-testplanning` voordat je hier iets van uitlegt.
