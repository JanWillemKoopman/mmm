---
description: "Maak de ruwe dataset schoon en klaar voor een MMM: samenvoegen tot de modelperiode, de kalender sluitend maken, ontbrekende waarden invullen met een duidelijke regel per kolom, en kalenderkenmerken toevoegen. Schrijft een voorbereide dataset plus een verslag van elke wijziging."
---

# MMM-data voorbereiden

Maak van een ruwe export een dataset om mee te modelleren, met elke bewerking vastgelegd.

Het punt van dit commando: **elke bewerking is een bewering over wat er is gebeurd.**
`fillna(0)` beweert dat er geen spend was. Middelen bij het samenvoegen beweert dat een variabele
een verhouding is. Niets hier gokt namens de gebruiker zonder dat te zeggen.

## Stappen

1. Controleer of `./mmm-workspace/spec.yaml` bestaat. Zo niet: "Draai eerst `/mmm-intakegesprek`:
   de regels voor het voorbereiden komen uit de rollen in de spec."

2. Laat de voorgestelde manier van invullen zien **voordat** je die toepast, en vraag de gebruiker
   die te bevestigen of aan te passen:

   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'EOF'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   from mmm_ai.spec import load_spec
   from mmm_ai.utils.io import load_data
   from mmm_ai.data_prep import suggest_imputation

   spec = load_spec("./mmm-workspace/spec.yaml")
   df = load_data(spec.data_path)
   for col, how in suggest_imputation(spec, df).items():
       n = int(df[col].isna().sum()) if col in df.columns else 0
       print(f"{col:30s} {how:14s} ({n} missing)")
   EOF
   ```

   Leg uit wat elke regel beweert:

   | Regel | Bewering | Geschikt voor |
   |---|---|---|
   | `zero` | Er was geen activiteit | Mediaspend, impressies |
   | `ffill` | De laatst bekende stand bleef gelden | Prijs, distributie, aantal winkels |
   | `interpolate` | De reeks liep geleidelijk door het gat | Trage macro-economische reeksen |
   | `median` | Deze periode was gewoon | Laatste redmiddel: verkleint de variatie en trekt de coëfficiënt naar nul |
   | `drop` | De periode is onbruikbaar | Een ontbrekende target. Vul een target nooit in |
   | `leave` | Laat het framework beslissen | Zelden |

3. Draai de pipeline met de bevestigde regels:

   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'EOF'
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   from mmm_ai.spec import load_spec
   from mmm_ai.data_prep import prepare_dataset

   spec = load_spec("./mmm-workspace/spec.yaml")
   df, report = prepare_dataset(
       spec,
       impute_strategies=None,   # replace with the confirmed dict
       aggregate=False,          # True to collapse daily rows to the modelling period
       add_calendar=True,
   )

   out = pathlib.Path("./mmm-workspace/data"); out.mkdir(parents=True, exist_ok=True)
   df.to_csv(out / "prepared.csv", index=False)
   (out / "prep_report.md").write_text(report.to_markdown())
   print(report.to_markdown())
   print(f"\nWrote {len(df)} rows to {out / 'prepared.csv'}")
   EOF
   ```

4. Lees **elke** regel onder "Judgement calls to confirm" terug. Dat zijn de wijzigingen die
   kunnen veranderen wat de data betekent; laat ze niet voorbij scrollen.

5. Bied aan `spec.data_path` naar het voorbereide bestand te laten wijzen, en draai daarna
   `/mmm-data-analyseren` erop.

## Wat dit niet doet

Het is bewust voorzichtig. Het corrigeert **niet** voor inflatie, rekent geen valuta om, laat
geen uitschieters weg en past geen bewerking toe waar de gebruiker niet om vroeg. Die zijn
beschikbaar als `deflate`, `convert_currency` en `flag_outliers` in `mmm_ai.data_prep`, en elk
vraagt een beslissing die dit commando niet kan nemen.

Het lost ook de problemen niet op die eerder in de keten zitten: spend gedateerd op factuur in
plaats van uitzending, een kanaalindeling die campagnes laat vallen, of een target waarvan de
definitie halverwege veranderde. `/mmm-data-analyseren` vindt die; alleen een wijziging bij de
bron lost ze op.
