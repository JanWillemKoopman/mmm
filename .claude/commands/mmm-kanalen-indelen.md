---
description: Deel ruwe campagnenamen in bij modelkanalen met regels die na te gaan zijn, meld de dekking en de conflicten, en zet een lange export om naar één kolom per kanaal.
---

# MMM: kanalen indelen

Campagnenamen volgen de naamgeving van wie de media inkocht. Het model heeft een handvol kanalen
nodig. In deze indeling zit een verrassend groot deel van de fouten in een MMM, omdat ze meestal
één keer met de hand wordt gedaan en daarna nooit meer wordt gecontroleerd.

**Niet-ingedeelde spend boven 1% is een fout, geen afrondingsverschil.**

## Stappen

1. Stel het bestand, de kolom met campagnenamen en de kolom met spend vast. De uitvoer van
   `/mmm-data-verkennen` noemt ze, als dat is gedraaid.

2. Stel regels voor en meld de dekking:

   ```bash
   PLUGIN_ROOT="$(git rev-parse --show-toplevel)"
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$PLUGIN_ROOT" <<'PY'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))
   import pandas as pd
   from mmm_ai.taxonomy import suggest_rules, build_taxonomy, render_taxonomy_report

   FILE, NAME_COL, SPEND_COL = "data/raw/export.csv", "campaign_name", "spend"   # <-- edit

   df = pd.read_csv(FILE)
   rules  = suggest_rules(df[NAME_COL].dropna().unique())
   result = build_taxonomy(df, name_column=NAME_COL, spend_column=SPEND_COL, rules=rules)

   out = pathlib.Path("mmm-workspace/discovery"); out.mkdir(parents=True, exist_ok=True)
   (out / "taxonomy.md").write_text(render_taxonomy_report(result), encoding="utf-8")
   (out / "taxonomy.json").write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")

   print("PASS" if result.ok else "FAIL")
   print(f"Coverage: {result.coverage_rows:.1%} of rows, {result.coverage_spend:.1%} of spend")
   for e in result.errors:   print("ERROR:", e)
   for w in result.warnings: print("WARN :", w)
   print("\nChannels:")
   for ch, sp in sorted(result.channel_spend.items(), key=lambda kv: -kv[1]):
       print(f"  {ch:24s} {sp:>14,.0f}")
   if result.unmapped:
       print("\nUnmapped, by spend:")
       for u in result.unmapped[:20]:
           print(f"  {u['name'][:50]:52s} {u['spend']:>12,.0f}  ({u['rows']} rows)")
   for q in result.questions: print("\nQ:", q)
   PY
   ```

3. Laat de gebruiker de voorgestelde regels en de kanalen die eruit komen zien. **De voorgestelde
   regels zijn een concept om over te praten, geen antwoord.**

4. Werk de lijst met niet-ingedeelde namen af **op volgorde van spend**, niet op alfabet. Vraag
   bij elke naam bij welk kanaal hij hoort, en voeg dan een regel toe.

5. Controleer de conflicten. Waar twee regels dezelfde naam claimen, besliste de prioriteit:
   bevestig dat de uitkomst is wat de gebruiker wil, en geen toeval van de volgorde.

6. Bevestig de splitsingen die moeten blijven bestaan:
   * **Brand tegenover generic search**: samengevoegd beschrijft het getal geen van beide.
   * **Prospecting tegenover retargeting**: de ROAS van retargeting is het vaakst overschatte
     getal in een mediaplan.
   * **PMax** blijft een eigen kanaal, tenzij er een uitsplitsing is; zeg dat de coëfficiënt
     search, shopping, display en video door elkaar haalt.
   * **E-mail en andere organische kanalen**: wel carryover, maar geen ROAS, omdat er geen
     mediakosten zijn.

7. Is de dekking in orde, zet de lange export dan om naar de vorm voor het model:

   ```python
   from mmm_ai.taxonomy import apply_rules, pivot_to_channels
   df["channel"] = apply_rules(df, rules, name_column=NAME_COL)
   wide = pivot_to_channels(df, date_column="date", channel_column="channel",
                            value_columns={"spend": "sum", "impressions": "sum"},
                            freq="W-MON")
   wide.to_csv("mmm-workspace/prepared/media_wide.csv", index=False)
   ```

   Gebruik `sum` voor spend en impressies, `mean` voor verhoudingen en prijzen. Een prijs optellen
   over campagnes levert een getal zonder betekenis.

8. Bewaar de definitieve regels in `mmm-workspace/discovery/taxonomy_rules.json`, zodat de
   volgende verversing daarmee begint en niet vanaf nul.
