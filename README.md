# Media mix modeling voor data-analisten (mmm_ai)

Een stapsgewijze omgeving om een Marketing Mix Model (MMM) uit te voeren, ook als je nog nooit een MMM hebt gemaakt. Je werkt in Claude Code; Claude neemt je bij de hand, legt elke term in gewone taal uit en stopt bij elke stap tot jij akkoord geeft. Aan het eind heb je een leesbaar rapport met cijfers en advies.

> Deze repository bevat ook een testpagina voor een website (`index.html`, via Vercel). Dat staat los van de MMM-omgeving en is voor jou niet relevant.

## Wat krijg je?

Een rapport in gewone taal ([voorbeeld](examples/demo-uitvoer/reports/rapport_nl.html)) met:
- per kanaal wat een euro oplevert (ROAS), met een bandbreedte en hoe zeker we zijn;
- een oordeel over hoe betrouwbaar het model is (rood / oranje / groen) en waarom;
- een budgetadvies met voorzichtige tot ruime stappen;
- een experimentplan om de uitkomsten te toetsen;
- een lijst met aandachtspunten, zodat je weet waar je voorzichtig mee moet zijn.

## Wat heb je nodig?

- **Claude Code** (op het web of lokaal) met een eigen account. Alles loopt via Claude Code.
- **Een eigen Supabase-account en -project** voor je bedrijfsdata en resultaten. Instellen in 5 stappen: `docs/supabase.md`.
- Weekdata van minimaal ongeveer 2 jaar: je uitkomst (omzet of leads) en per kanaal de besteding.
- Een ervaren collega die je conclusies controleert voordat je ze doorgeeft.

## Starten

1. Maak een kopie van deze repository (knop *Use this template*, of fork hem) en houd hem **privé**.
2. Open hem in Claude Code en typ **`/mmm-run`**. Claude controleert wat er al is en begint bij de eerste stap. Je **plaatst je databestand (CSV of Excel) gewoon in de chat**: Claude onderzoekt het, maakt het samen met jou schoon en slaat het op in je eigen Supabase-project (`/mmm-data-uploaden`).
3. Wil je eerst oefenen? Vraag Claude om de **demodata** (`data/demo/`) te gebruiken. De bekende uitkomst staat in `examples/demo-uitvoer/`, zodat je kunt vergelijken.

Eenmalig per sessie maakt Claude de Python-omgeving aan:

```bash
uv venv .venv-mmm --python 3.12
uv pip install --python .venv-mmm/bin/python -r requirements-lock.txt -e .
```

## Hoe werkt het?

`/mmm-run` loopt door deze stappen en stopt na elke stap:

| Stap | Wat gebeurt er? |
|---|---|
| Intake | Een paar vragen over je bedrijf, kanalen en data |
| Data-audit | Controle of je data genoeg is voor een MMM (en wat er mist) |
| Priors | Aannames vooraf, uitgelegd en door jou goedgekeurd |
| Model fitten | Het model wordt berekend |
| Diagnose | Is het rekenwerk betrouwbaar? Voorspelt het ongeziene weken goed? |
| Budget | Wat levert een andere verdeling van het budget op? |
| Experimenten | Welke test bevestigt de uitkomsten het best? |
| Rapport | Het Nederlandse rapport (`mmm-workspace/reports/rapport_nl.html`) |

Je hoeft de commando's niet te kennen: `/mmm-run` kiest de goede. Uitleg van alle vakbegrippen staat in `docs/begrippen.md`.

## Privacy

- Je werkmap `mmm-workspace/` staat in `.gitignore` en komt dus nooit per ongeluk in git.
- Echte klantdata hoort alleen in je eigen Supabase-project of lokaal in `data/` (genegeerd door git). Alleen `data/demo/` is gedeeld.
- Geheimen (Supabase-sleutels) horen alleen in omgevingsinstellingen, nooit in de repository.

## Eerlijke grenzen

Een MMM geeft schattingen, geen bewijs van oorzaak en gevolg. De uitkomsten zijn alleen zo goed als je data, en zonder experiment hangt het model deels op aannames. Het rapport zegt dat steeds. Neem belangrijke beslissingen pas na een test en na controle door iemand met ervaring.

## Meer lezen

- `CLAUDE.md`: de spelregels voor Claude in deze omgeving (stoppen bij poorten, communicatie voor analisten)
- `docs/begrippen.md`: alle vakbegrippen in gewone taal
- `docs/backlog-mmm.md`: wat er nog gebouwd moet worden
- `THIRD_PARTY.md`: de herkomst van de overgenomen onderdelen (agent-mmm en PyMC Labs) en hun licenties

## Tests

```bash
.venv-mmm/bin/python -m pytest -q -m "not slow"   # snel, ~20 s
.venv-mmm/bin/python -m pytest -q -m slow         # fit echt een klein model
```
