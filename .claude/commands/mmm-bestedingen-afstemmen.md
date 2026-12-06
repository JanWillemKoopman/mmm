---
description: Stem de gemodelleerde mediaspend af met het grootboek van finance, benoem de vorm van elk verschil, en maak het verschillenrapport dat nodig is voordat uitkomsten worden gepresenteerd.
---

# MMM: bestedingen afstemmen

Platformexports en het grootboek zijn het nooit eens. De **vorm** van het verschil is de
diagnose.

Een model met mediabedragen die finance niet herkent, overleeft de eerste review met de CFO
niet, en terecht: als het model het geld niet kan verantwoorden, meet zijn ROAS iets anders dan
het geld.

## Stappen

1. Haal het overzicht van finance op: mediakosten per periode, op dezelfde basis die het model
   gaat gebruiken. Vraag uitdrukkelijk of het bruto of netto is van bureaufees, ad serving en
   belasting.

2. Stem af:

   ```bash
   PLUGIN_ROOT="$(git rev-parse --show-toplevel)"
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$PLUGIN_ROOT" <<'PY'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))
   import pandas as pd
   from mmm_ai.reconciliation import reconcile_spend, render_reconciliation_report

   modelled = pd.read_csv("mmm-workspace/prepared/media_wide.csv")
   finance  = pd.read_csv("data/raw/finance_media_cost.csv")          # <-- edit

   rec = reconcile_spend(
       modelled, finance,
       date_column="date",
       finance_spend_column="media_cost",                            # <-- edit
       freq="W-MON",
       tolerance=0.02,
       max_total_variance=0.05,
   )

   out = pathlib.Path("mmm-workspace/discovery"); out.mkdir(parents=True, exist_ok=True)
   (out / "reconciliation.md").write_text(render_reconciliation_report(rec), encoding="utf-8")
   (out / "reconciliation.json").write_text(json.dumps(rec.to_dict(), indent=2), encoding="utf-8")

   print("PASS" if rec.ok else "FAIL")
   print(f"Modelled {rec.modelled_total:,.0f} vs ledger {rec.finance_total:,.0f} ({rec.total_pct:+.2%})")
   print(f"Pattern: {rec.pattern}")
   print(f"Within tolerance: {rec.n_within_tolerance}/{rec.n_periods} periods")
   for e in rec.errors:    print("ERROR:", e)
   for w in rec.warnings:  print("WARN :", w)
   for q in rec.questions: print("Q    :", q)
   PY
   ```

3. Leg het patroon samen met de gebruiker uit:

   | Patroon | Gebruikelijke oorzaak | Volgende stap |
   |---|---|---|
   | `aligned` | — | Akkoord halen en door |
   | `constant_shortfall` | Bureaufees, ad serving, btw alleen in het grootboek | Kies bewust bruto of netto; gebruik dezelfde basis in de gemelde ROAS |
   | `constant_excess` | Dubbeltelling, of verschil in valuta- of belastingbasis | Zoek de campagnes die dubbel zijn geteld |
   | `drifting` | Een kanaal dat halverwege is toegevoegd en nooit is ingedeeld | Zoek waar de afwijking begint; kijk wat toen startte |
   | `timing_shift` | Het platform meldt de uitzending, het grootboek de factuur | Stem af op uitzenddatum: deze maakt carryover direct kapot |
   | `isolated_spikes` | Kortingen, creditnota's, compensaties | Benoem ze een voor een; strijk ze niet glad |
   | `unstructured` | De bronnen meten niet hetzelfde | Controleer eerst de koppelsleutels opnieuw |

4. Let op: `timing_shift` kan op totalen slagen en per periode zakken. Dat is voor een MMM erger
   dan een verschil in niveau, niet beter: de totalen kloppen en de periodes niet, en dat maakt
   de schatting van carryover direct kapot.

5. **Haal akkoord voordat het model wordt gebouwd**, niet pas als de uitkomsten worden
   gepresenteerd. Leg in `mmm-workspace/discovery/reconciliation.md` vast wie akkoord gaf en op
   welke basis.
