# Je bedrijfsdata in Supabase

Je bedrijfsdata en je resultaten staan in een **eigen Supabase-project**, niet in deze repository. Zo blijft klantdata uit git, en gaat er niets verloren als een Claude Code-sessie stopt (een cloudsessie is tijdelijk).

**Supabase** is een online database. Je maakt er gratis een project aan, en deze omgeving schrijft er tabellen in met jouw data, jouw runs en jouw rapporten.

## Eenmalig instellen

1. **Maak een Supabase-account en een nieuw project** op supabase.com. Kies een regio in Europa. Gebruik een apart project voor MMM; deel het liever niet met een andere app.
2. **Haal je gegevens op** in het project onder *Project Settings → API*: de *Project URL* en de **service_role-sleutel**.
   - De service_role-sleutel geeft volledige toegang tot je database. Deel hem met niemand, zet hem nooit in een bestand in de repository en nooit in een chatbericht.
3. **Zet ze als omgevingsvariabelen** in de omgevingsinstellingen van Claude Code (niet in de repository):
   - `SUPABASE_URL`: de Project URL
   - `SUPABASE_SERVICE_KEY`: de service_role-sleutel
   - `MMM_TABEL_PREFIX`: het voorvoegsel van je tabellen. Laat dit weg voor het standaard `mmm_`.
4. **Maak de tabellen aan.** Genereer de SQL en plak die in de *SQL Editor* van je project:
   ```bash
   .venv-mmm/bin/python -I scripts/supabase_sql.py --prefix mmm_
   ```
   Het voorvoegsel wordt voor elke tabelnaam gezet (bijvoorbeeld `mmm_datasets`). Alleen de service role mag erbij: rijbeveiliging staat aan en er zijn geen policies, dus anonieme bezoekers komen er niet bij.
5. **Controleer de verbinding:**
   ```bash
   .venv-mmm/bin/python -I scripts/supabase_opslaan.py controleer
   ```
   Je ziet "Verbinding werkt" of een uitleg wat er mist.

## Zo werk je ermee

**De gewone route:** plaats je bestand (CSV of Excel) in de chat van Claude Code. Claude gebruikt `/mmm-data-uploaden`: het onderzoekt het bestand, legt vragen aan je voor, maakt de data schoon, laat je het resultaat controleren en slaat het pas op na jouw akkoord. De commando's hieronder zijn wat Claude daarvoor gebruikt; je kunt ze ook zelf draaien.

| Wat | Commando |
|---|---|
| Je data uploaden (CSV met een datumkolom en een kolom per variabele) | `scripts/supabase_opslaan.py upload-data --csv data/mijn_data.csv --naam "Mijn bedrijf 2024"` |
| De data ophalen voor het model | `scripts/supabase_opslaan.py laad-data --dataset "Mijn bedrijf 2024" --uit data/mijn_data.csv` |
| Een run opslaan | `scripts/supabase_opslaan.py sla-run-op --dataset "Mijn bedrijf 2024" --run <run_id>` |
| Een rapport opslaan | `scripts/supabase_opslaan.py sla-rapport-op --run-uuid <uuid> --bestand mmm-workspace/reports/rapport_nl.html` |
| Overzicht van alles wat er staat | `scripts/supabase_opslaan.py lijst` |

(Alle commando's beginnen met `.venv-mmm/bin/python -I`.)

`data/` staat in `.gitignore`, dus het CSV-bestand dat je ophaalt komt niet in git. Het model werkt daarna zoals normaal met dat bestand; `/mmm-run` vraagt om het pad.

## Wat staat waar?

| Tabel | Inhoud |
|---|---|
| `datasets`, `datapunten` | Je data in lang formaat (periode, kolom, waarde). Een andere kolomindeling vraagt dus geen aanpassing van de tabellen |
| `specs` | De spec (kanalen, controles, doel) |
| `runs`, `kanaalresultaten` | Elke modelrun, met per kanaal de ROAS en het 90%-interval |
| `budgetplannen`, `rapporten` | De budgetscenario's en de opgeslagen rapporten |
| `stappen` | Voortgang per stap, zodat een nieuwe sessie weet waar je was gebleven |

Niet in Supabase: de zware modelbestanden (`.nc`). Die staan in `.gitignore` en horen eventueel op een Modal Volume. Het is niet erg als ze kwijtraken: je kunt het model opnieuw fitten.

## Als er iets misgaat

- **"niet ingesteld":** de omgevingsvariabelen staan er niet. Start Claude Code opnieuw na het instellen.
- **"weigert de toegang (401/403)":** je gebruikt waarschijnlijk de anon-sleutel. Gebruik de service_role-sleutel.
- **"De tabel ... bestaat niet":** stap 4 is nog niet gedaan, of het voorvoegsel in `MMM_TABEL_PREFIX` klopt niet met dat van de SQL.
