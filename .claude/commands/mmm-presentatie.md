---
description: "Bouw presentaties (decks) voor stakeholders vanuit de modeluitkomsten: verhaal per dia, grafiekspecificaties, sprekersnotities en te verwachten bezwaren, voor CMO, CFO, Marketing Ops en Data Science."
---

# MMM presenteren

Maakt van de modeluitkomsten een **betoog** voor een bepaalde zaal: een bewering, het bewijs
ervoor, de eerlijke grenzen van dat bewijs, en de beslissing die het ondersteunt.

De uitvoer is een deck-spec, geen opgemaakt bestand. De inhoud is als tekst te beoordelen en er
kan over worden gediscussieerd voordat iemand tijd in de opmaak steekt.

## Stappen

1. Vraag voor welke doelgroep, of bouw ze alle vier. Het zijn echt verschillende betogen uit
   hetzelfde model: schrijf niet één deck met vier titels.

2. Verzamel wat de decks nodig hebben: het oordeel uit de diagnose, het aandeel van de baseline,
   bijdragen met intervallen, de voorgestelde herverdeling, eventuele experimenten, en de
   voorbehouden over de data uit het verkennen en afstemmen.

3. Bouw:

   ```bash
   PLUGIN_ROOT="$(git rev-parse --show-toplevel)"
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$PLUGIN_ROOT" <<'PY'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))
   from mmm_ai.reports.deck import build_deck, write_deck, AUDIENCES

   contributions = {                                                  # <-- from the fitted model
       "tv":           {"contribution_share": 0.31, "roas": 1.4, "roas_low": 0.6, "roas_high": 2.6},
       "search_brand": {"contribution_share": 0.24, "roas": 8.2, "roas_low": 3.0, "roas_high": 14.0},
   }
   reallocation = [
       {"channel": "tv", "current_share": 0.40, "proposed_share": 0.34, "rationale": "saturated at current spend"},
   ]

   for audience in AUDIENCES:            # cmo, cfo, mops, ds
       deck = build_deck(
           audience,
           company="...", target_label="revenue",
           tier="WARN",                  # from diagnostics
           baseline_share=0.62,
           contributions=contributions,
           reallocation=reallocation,
           experiments=[],               # [] when none have been run — this is load-bearing
           roadmap_questions=[],
           data_caveats=[],
       )
       path = write_deck(deck, base=".")
       print(f"{audience}: {len(deck.slides)} slides -> {path}")
   PY
   ```

4. Lees elk deck terug en controleer of het betoog staat:
   * Lees **alleen de koppen, op volgorde**. Samen moeten ze het hele verhaal zijn. Zo niet, dan
     is het een verzameling dia's en geen betoog.
   * Elke kop beweert iets. "Display levert bij de huidige spend minder op dan het kost", nooit
     "Prestaties per kanaal".
   * Onzekerheid staat op de dia, niet in een bijlage.
   * Elke grafiek heeft een uitgesproken boodschap.
   * Het deck eindigt met een verzoek met een eigenaar en een datum.

5. Oefen de bezwaren. Elke dia draagt de vraag die hij oproept, met een antwoord. De voorspelbare:
   *waarom is de baseline zo groot*, *welk getal zet ik in het plan*, *we zitten vast aan
   contracten*, *waarom is dit veranderd sinds de vorige keer*, *het platform zegt 8x ROAS*.

**In deze repository (CLAUDE.md, regel 11):** het eindproduct is altijd een Claude-artifact (presentatie: artifacttype Slides; rapport: document- of dashboard-artifact), in ontwerpsysteem Meridian tenzij de gebruiker anders kiest. Geef de link in het antwoord.

6. Maak de opmaak pas als het betoog is afgestemd. De deck-spec is Markdown en is netjes om te
   zetten naar HTML, PowerPoint of Slides; houd de spec als bron, zodat de volgende verversing
   een betoog aanpast en geen dia-bestand.

Laad `mmm-presenteren` voordat je hier iets van schrijft of beoordeelt.
