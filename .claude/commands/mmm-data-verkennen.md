---
description: "Breng een map met ruwe, ongestructureerde marketingdata in kaart: datumformaten, grain, valuta en de rol van kolommen afleiden, koppelingen voorstellen, en de lijst maken van vragen die beantwoord moeten zijn voordat de data te vertrouwen is. Alleen-lezen."
---

# MMM-data verkennen

Richt dit vóór al het andere op een map met ruwe exports. Het leest alles en beslist niets.

**Het waardevolste wat het oplevert, is een lijst met vragen.** Sla die niet over.

## Stappen

1. Vraag de gebruiker waar de ruwe data staat, als die dat nog niet heeft gezegd. Een map, een
   bestand of meerdere.

2. Draai de verkenning:

   ```bash
   PLUGIN_ROOT="$(git rev-parse --show-toplevel)"
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   RAW_DIR="${1:-data/raw}"

   "$PY" -P - "$PLUGIN_ROOT" "$RAW_DIR" <<'PY'
   import sys, pathlib, json
   plugin_root, raw_dir = sys.argv[1], sys.argv[2]

   lib = pathlib.Path(plugin_root) / "lib"
   if lib.exists():
       sys.path.insert(0, str(lib))
   try:
       from mmm_ai.discovery import discover, render_discovery_report
   except ImportError:
       print("ERROR: mmm_ai not importable. Expected it at", lib)
       raise SystemExit(1)

   report = discover(raw_dir)

   out = pathlib.Path("mmm-workspace/discovery")
   out.mkdir(parents=True, exist_ok=True)
   (out / "discovery.md").write_text(render_discovery_report(report), encoding="utf-8")
   (out / "discovery.json").write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")

   print(f"Files profiled: {len(report.files)}")
   print(f"Proposed grain: {report.recommended_grain}")
   if report.recommended_date_range:
       print(f"Usable window: {report.recommended_date_range[0]} -> {report.recommended_date_range[1]}")
   print(f"\nBLOCKING QUESTIONS ({len(report.blocking_questions)}):")
   for q in report.blocking_questions:
       print(f"\n  [{q['topic']}] {q['question']}")
       print(f"      why: {q['why']}")
   print(f"\nOther questions: {len(report.open_questions) - len(report.blocking_questions)}")
   for w in report.warnings:
       print(f"\nWARNING: {w}")
   print("\nFull report: mmm-workspace/discovery/discovery.md")
   PY
   ```

3. Lees `mmm-workspace/discovery/discovery.md` en loop met de gebruiker door wat er is gevonden:
   wat elk bestand lijkt te zijn, de voorgestelde grain en periode, en waar de bronnen niet op
   elkaar aansluiten.

4. **Stel de blokkerende vragen.** Niet als een lijst die je in één keer neerlegt: werk ze door,
   een paar tegelijk, in de volgorde waarin ze het werk raken. Leg uit waarom elke vraag ertoe
   doet; het rapport geeft bij elke vraag de reden.

5. Leg de antwoorden vast in `mmm-workspace/discovery/answers.md`, zodat niets opnieuw wordt
   gevraagd en de beslissingen later na te gaan zijn.

6. Ga niet door naar `/mmm-kanalen-indelen` of `/mmm-intakegesprek` voordat de blokkerende vragen
   zijn beantwoord. Wil de gebruiker toch verder, zeg dan duidelijk welke aannames er namens hem
   worden gedaan, en schrijf die in `answers.md` als aannames, niet als feiten.

## Opmerkingen

* Verkennen is alleen-lezen. De bronbestanden worden nooit aangepast.
* Bij een heel grote map: maak hem smaller met `discover(root, patterns=["**/*.csv"])`, of geef
  `sample_rows=50_000` mee voor een snelle eerste ronde.
* Laad `mmm-ruwe-data` voordat je de uitvoer uitlegt.
