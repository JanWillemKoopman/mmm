---
description: "Eerste setup van mmm-ai na het klonen. Leidt een nieuwe gebruiker stap voor stap door de Python-omgeving, optionele opslag in Supabase, Claude Code op het web en een korte proefrit op de demodata, en legt de uitkomst vast in mmm-instellingen.json. Gebruik ook als de gebruiker zegt \"start de setup\" of \"ik wil een media mix model maken\" en de setup nog niet is gedaan."
---

# MMM-setup: de begeleide eerste start

De gebruiker heeft deze repository net geopend in Claude Code op het web (claude.ai/code), de omgeving
waarvoor mmm-ai is gemaakt, en heeft het nog nooit gebruikt. (De terminalversie werkt ook; de
verschillen staan hieronder.) De gebruiker kent data, maar geen MMM en geen Python-installaties. Volg
"Communicatie: MMM voor beginners" in `CLAUDE.md`: kort, gewoon Nederlands, één ding tegelijk, en stop
voor een antwoord waar **Vraag** staat.

Elk bericht in de setup begint met `**Setup, stap N van 4 – <naam>**` en eindigt met
`**Volgende stap:** ...`. De vier stappen: 1 Python-omgeving, 2 Opslag kiezen,
3 De omgeving bewaren, 4 Proefrit.

## 0. Welkom (één keer)

In hoogstens 5 zinnen: wat mmm-ai doet (helpt een media mix model te maken: welk deel van de
resultaten van elk marketingkanaal komt, en hoe je het budget beter verdeelt), dat de setup 4 korte
stappen heeft, dat er niets met iemand wordt gedeeld, en dat de installatie een paar minuten duurt.
Zeg er in één zin bij: alles draait hier in Claude Code; alleen als een model ooit te zwaar wordt, zegt
Claude dat en raadt het extra rekenkracht (Modal) aan. Nu hoeft daarvoor niets te worden geregeld.
**Vraag** of je mag beginnen.

## 1. Python-omgeving

Controleer eerst, verander niets:

```bash
python3 -I lib/mmm_ai/env_setup.py check --profile pymc; command -v uv; uv --version
```

* `.venv-mmm` bestaat en de controle slaagt → zeg dat in één zin en ga door.
* Anders: zeg dat je de rekensoftware (pymc-marketing en aanverwante pakketten, op de vaste versies
  in `requirements-lock.txt`) installeert in een aparte map `.venv-mmm` in dit project, en dat het 3
  tot 10 minuten duurt. **Vraag** om akkoord, en draai dan:

  ```bash
  uv venv .venv-mmm --python 3.12 && uv pip install --python .venv-mmm/bin/python -r requirements-lock.txt -e .
  ```

  * Geen `uv`: installeer het nooit zelf met een gedownload script. Geef de gebruiker het commando van
    https://docs.astral.sh/uv/ voor diens systeem (op een Mac: `brew install uv`), vraag of de
    gebruiker het draait, en ga daarna verder. In een cloudsessie is `uv` er normaal al.
  * Python 3.12 ontbreekt: `uv` downloadt het zelf; is dat geblokkeerd, zeg dan in één zin wat er
    misging.
* Draai daarna de snelle tests (ongeveer 20 seconden) en meld alleen het oordeel:

  ```bash
  .venv-mmm/bin/python -m pytest -q -m "not slow"
  ```

## 2. Opslag kiezen (Supabase, optioneel)

Leg in hoogstens 4 korte zinnen uit:

* Alles werkt **zonder** Supabase: elk model is een map in `mmm-projecten/` op deze computer. Advies
  voor een eerste keer en voor werken op je eigen computer.
* **Met** Supabase wordt per model een korte samenvatting (stappen, afspraken, uitkomsten per kanaal;
  nooit de ruwe data of het modelbestand) bewaard in een eigen database. Handig als je in Claude Code
  op het web werkt (die computer wordt na een tijd gewist, dus lokaal werk verdwijnt) of als
  collega's de uitkomsten willen zien.

**Vraag:** met een eigen Supabase-project (advies in Claude Code op het web, waar
`CLAUDE_CODE_REMOTE=true`: anders zijn je modellen weg zodra de cloudcomputer wordt opgeruimd), of
zonder (prima voor een eerste keer, en op je eigen computer)? Hoogstens 3 opties.

**Zonder:**
```bash
python3 -I lib/mmm_ai/projecten.py instellingen --zonder-supabase
```

**Met:**
1. Controleer of de Supabase-connector voor je beschikbaar is (tools met namen als `*supabase*`,
   bijvoorbeeld `list_projects`, `apply_migration`, `execute_sql`). Zo niet, zeg de gebruiker dat die
   Supabase als connector moet koppelen in de Claude-instellingen (claude.ai → Settings → Connectors)
   of, in de terminalversie, als MCP-server, en daarna een nieuwe sessie moet starten. Schrijf dan
   voorlopig de instellingen "zonder", zodat de setup kan afronden, en zeg dat `/mmm-setup` later
   opnieuw kan. Vraag niet om API-sleutels: die horen nooit in deze repository of in de chat.
2. Toon de projecten (`list_projects`). Raad een **apart, leeg project** voor MMM aan: de tabellen
   gebruiken alleen namen die met `mmm_` beginnen, maar een apart project houdt andere apps
   gescheiden. **Vraag** welk project (op naam; laat nooit kale id's zien als keuze).
3. Voer `sql/mmm_schema.sql` ongewijzigd uit als migratie met de naam `mmm_schema`
   (`apply_migration` op dat project). Het maakt alleen tabellen en functies `mmm_*` aan en kan veilig
   opnieuw worden gedraaid.
4. Controleer: `select * from mmm_overzicht();` moet werken (een leeg resultaat is prima).
5. Bewaar de keuze:
   ```bash
   python3 -I lib/mmm_ai/projecten.py instellingen --supabase-project PROJECT_ID
   ```

## 3. De omgeving bewaren (Claude Code op het web, `CLAUDE_CODE_REMOTE=true`)

Leg in 2 zinnen uit: deze sessie draait op een computer in de cloud die na een tijd wordt opgeruimd; de
installatie van stap 1 zou dan elke keer opnieuw nodig zijn. **Vraag** of je die mag bewaren als
setupscript van de omgeving, zodat nieuwe sessies meteen klaar zijn. Zo ja, gebruik de omgevingstools
(`get_environment`, daarna `update_environment` of `create_environment`, zoals hun beschrijving zegt)
met dit script, dat je in stap 1 zelf hebt gedraaid:

```bash
if [ -d mmm-ai ]; then cd mmm-ai; fi
if [ -f requirements-lock.txt ] && [ ! -x .venv-mmm/bin/python ]; then
  uv venv .venv-mmm --python 3.12 && uv pip install --python .venv-mmm/bin/python -r requirements-lock.txt -e .
fi
```

Pas de mapnaam in de eerste regel aan naar de map waarin deze repository is gekloond (het script begint
in de map waarin de checkouts staan). Zeg er ook bij: lokale modellen gaan verloren als de
cloudcomputer wordt opgeruimd, tenzij ze in Supabase staan (stap 2).

Terminalversie op de eigen computer van de gebruiker: sla deze stap over met één zin (de installatie
blijft op die computer staan).

## 4. Proefrit en afronden

Leg vast dat de setup klaar is:
```bash
python3 -I lib/mmm_ai/projecten.py instellingen --setup-klaar
```

**Vraag** daarna wat de gebruiker eerst wil (advies voorop):

1. **Proefrit op de demodata** (advies voor een eerste keer): 104 weken verzonnen data met een bekend
   antwoord. `python3 -I lib/mmm_ai/projecten.py nieuw --klant "Demo" --soort demo`, daarna
   `/mmm-starten`. De data staat in `data/demo/example_dataset.csv`.
2. **Direct een model voor een klant:** `/mmm-starten` (dat vraagt de naam van de klant en de data).
3. **Later:** zeg dat de volgende sessie begint met het overzicht van de modellen.

## Regels

* Zet nooit sleutels, tokens of wachtwoorden in de repository, `mmm-instellingen.json` of de chat.
* `mmm-instellingen.json`, `mmm-projecten/`, `mmm-workspace` en `.venv-mmm/` worden door git genegeerd;
  controleer dat met `git check-ignore -v mmm-instellingen.json mmm-projecten/` en pas `.gitignore`
  aan als het niet zo is (vraag eerst).
* `/mmm-setup` opnieuw draaien is veilig: het controleert elke stap en verandert alleen wat de
  gebruiker vraagt.
