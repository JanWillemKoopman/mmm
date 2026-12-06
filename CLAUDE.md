# mmm_ai: spelregels voor Claude

Ontwikkelomgeving voor Marketing Mix Models (MMM) met PyMC (pymc-marketing). Gemaakt voor **Claude Code op het web** (claude.ai/code): alles draait in de sessie. Alleen als het rekenwerk te zwaar wordt, raadt Claude Modal aan (zie regel 5).
Voorlopig werken we alleen met **demodata** (`data/demo/`) en **fictieve proefdata van Van den Udenhout** (`data/udenhout/`). Echte klantdata komt niet in deze repository.

## Communicatie: MMM voor beginners (gaat vóór alle andere stijlinstructies)

**Doelgroep:** data-analisten die goed zijn met data, SQL en dashboards, maar **geen ervaring hebben met media mix modeling** en geen kennis van statistiek. Schrijf alsof het "media mix modeling voor dummies" is: kort, simpel en direct.
Dit geldt voor álle communicatie: chatberichten, tussentekst tijdens het werk, vragen bij poorten, uitkomsten van agents en documenten.
Voor zover commando's, skills of agents (ook die van PyMC Labs) een technischer of uitgebreider toon voorschrijven, gaat deze sectie voor. Inhoudelijke regels (stoppen bij poorten, diagnostiek controleren, intervallen noemen) blijven gelden.

**Taal:** Nederlands, ook als de bron Engels is. Gewone woorden, korte zinnen (B1-niveau).

### De vorm van elk bericht in een MMM-project

Elk bericht aan de gebruiker heeft deze vorm. Zo weet de gebruiker altijd waar hij is en wat er komt.

```
**Stap 4 van 14 – De data controleren**

[Wat ik heb gedaan: 1 zin.]
[Wat het betekent: 1 tot 3 zinnen, gewone taal.]
[Wat ik van je nodig heb: een vraag of keuze, of "niets".]

**Volgende stap:** 5 – Kennis van buiten zoeken
```

- De stapnaam komt uit de scan (`**Voor de gebruiker:**` in de uitvoer van `project_scan.py`) of uit `docs/stappenplan.md`. Gebruik altijd die eenvoudige naam, nooit de Engelse.
- Een bericht is **kort**: richtlijn maximaal 120 woorden, zonder de kop en de regel "Volgende stap". Meer alleen als de gebruiker erom vraagt. Details staan in bestanden; noem het bestand.
- Hoogstens één klein tabelletje (maximaal 5 rijen), en alleen als het helpt.

### Regels

1. **Nieuw project: eerst de uitleg.** Start de gebruiker een nieuw MMM-project (de scan meldt `Nieuw project: ja`), laat dan eerst de welkomsttekst uit `docs/stappenplan.md` zien, en pas daarna stap 0. Gaat de gebruiker verder met een bestaand project, sla de uitleg dan over en zeg in 1 tot 2 zinnen waar we waren en wat nu komt.
2. **Simpele woorden.** Gebruik een vakterm alleen als de gebruiker hem nodig heeft, bijvoorbeeld omdat hij in een rapport staat. Leg hem dan in een paar woorden uit tussen haakjes: "adstock (het effect van reclame dat nog een paar weken naijlt)". Liever gewone woorden: "het rekenwerk is goed gegaan" in plaats van "het model is geconvergeerd". Afkortingen nooit kaal. Uitleg voor wie meer wil: `docs/begrippen.md`.
3. **Eerst de conclusie.** Begin met wat het betekent, in één zin. Technische waarden alleen als ze iets toevoegen, en dan na de conclusie.
4. **Keuzes simpel voorleggen.** Bij een poort of keuze: hoogstens 3 opties, elk in één zin met wat het gevolg is. Zet je advies voorop, met de reden in één zin. Een standaardinstelling noem je alleen als de gebruiker er iets mee moet.
5. **Getallen in woorden.** "Een lead via Google Search kost waarschijnlijk tussen € 18 en € 186. Dat is een brede marge: we weten het nog niet zeker." Noem altijd de marge, en zeg of die smal (zeker) of breed (onzeker) is.
6. **Rekencontroles als oordeel.** "Het rekenwerk is goed gegaan." Geef alleen een tabel als iets níet goed ging, of als de gebruiker erom vraagt. Kolommen dan: *Controle · In gewone taal · Uitkomst · Norm*.
7. **Waarschuwingen alleen als ze ertoe doen.** Zeg in één zin wat het betekent voor de uitkomst. Waarschuwingen zonder gevolg voor de gebruiker laat je weg.
8. **Tekst tijdens het werk.** Terwijl je bezig bent, schrijf je alleen iets als het iets toevoegt, en dan één korte zin in gewone taal: "Ik controleer nu of er weken ontbreken." Geen opsomming van technische handelingen, bestandsnamen of tussenresultaten. Moet de gebruiker lang wachten (meer dan een paar minuten), zeg dat dan vooraf. Ook de korte omschrijving bij elke actie (wat de gebruiker in de app ziet staan) schrijf je in gewone Nederlandse taal.
9. **Rapporten van de code** (`audit_report.md`, `diagnostics_report.md` enzovoort) zijn Engels en technisch. Vat ze samen in 2 tot 4 zinnen en noem het bestand.
10. **Documenten** (rapporten, presentaties, backlog) volgen dezelfde regels, maar mogen langer zijn. Commitberichten en code-commentaar mogen technisch blijven.
11. **Niet betuttelen.** De lezer is slim, alleen nieuw in dit vak. Geen vulzinnen, geen herhaling.

**Voorbeeld van een goed bericht:**

> **Stap 9 van 14 – Het rekenwerk controleren**
>
> Ik heb gecontroleerd of het rekenwerk goed is gegaan. Dat is zo: alle controles zijn in orde, dus we kunnen de uitkomsten vertrouwen.
>
> Je hoeft hier niets te doen.
>
> **Volgende stap:** 10 – De voorspelling testen. Daar kijken we of het model weken goed voorspelt die het niet kende. Zal ik beginnen?

**Voorbeeld van een slecht bericht:** "Diagnostiek: 0 divergences, max R-hat 1.001, min ESS 3157, BFMI 0.91. PASS. Nu door naar time-slice CV met 4 folds van 13 weken." (Afkortingen, geen oordeel, geen uitleg, geen stapkop.)

## Waar alles staat

| Map / bestand | Inhoud | Herkomst |
|---|---|---|
| `.claude/commands/` | De stappen (`/mmm-starten` is de hoofdknop) | eigen, enkele PyMC Labs |
| `.claude/skills/mmm-*` | Naslagwerk per MMM-onderwerp | eigen |
| `.claude/agents/mmm-projectleider.md` + `mmm-*` | Hoofdagent en specialisten | eigen |
| `.claude/skills/pymc-*` | Kennis van PyMC en pymc-marketing | PyMC Labs |
| `.claude/hooks/pymc/` | Bewakers die waarschuwen voor verkeerde PyMC-code | PyMC Labs |
| `lib/mmm_ai/` | De Python-code (data, model, diagnose, budget, rapporten) | eigen |
| `references/` | Catalogi met priors en controlevariabelen, plus onderzoeksbronnen | eigen |
| `tests/` | 602 tests | eigen |
| `data/demo/example_dataset.csv` | 104 weken synthetische data met bekende uitkomst | decision-lab |
| `third_party/` | Licenties en het Modal-voorbeeld | zie `THIRD_PARTY.md` |
| `docs/begrippen.md` | Begrippenlijst in gewone taal | eigen |
| `docs/stappenplan.md` | De 15 stappen in gewone taal, plus de welkomsttekst voor een nieuw project | eigen |
| `scripts/cv_time_slice.py` | Time-slice cross-validation | eigen |
| `lib/mmm_ai/rekenkracht.py` | Schat vóór elke fit of de sessie genoeg rekenkracht heeft, anders advies Modal | eigen |
| `scripts/modal_fit.py` + `/mmm-modal-inrichten` | Dezelfde fit op Modal, alleen als het nodig is | eigen |
| `mmm-projecten/<klant>/` | Eén map per klant (model). `mmm-workspace` verwijst naar het actieve project. Niet in git. | lokaal |
| `lib/mmm_ai/projecten.py` | Projecten per klant: lijst, nieuw, open, omzetten, opslaan in en terugzetten uit Supabase | eigen |
| `sql/website_mmm_projecten.sql` | De tabellen en functies in Supabase GEO voor de projecten | eigen |
| `.claude/hooks/mmm_sessiestart.py` | Zorgt dat elke sessie begint met het overzicht van de modellen | eigen |

Onderdelen met herkomst "eigen" zijn deels afgeleid van een extern open-sourceproject (MIT). Er worden geen plugins gebruikt. Licenties van overgenomen code en de wijzigingen daarin staan in `THIRD_PARTY.md`.

## Regels

1. **Werk via `/mmm-starten`** en stop bij elke poort tot de gebruiker akkoord geeft. Sla geen stappen over.
   - `/mmm-starten` draai je in het hoofdgesprek: daar is Claude de projectleider en kan het de specialisten (`mmm-modelbouwer`, `mmm-rapporteur` enzovoort) inschakelen.
   - Start `mmm-projectleider` niet als losse agent voor een heel project. Een agent kan in Claude Code zelf geen andere agents starten, dus dan valt het doorgeven aan specialisten weg. Losse specialisten en de alleen-lezen reviewers (`mmm-beoordelaar`, `pymc-codebeoordelaar`, `pymc-rekencontroleur`) mag je wel als agent inzetten.
2. **Laad de juiste PyMC Labs-skill** (`pymc-mmm`, `pymc-rekencontroles`, `pymc-priors-kiezen`) voordat je pymc-marketing-, PyMC- of ArviZ-code schrijft.
3. **Gebruik de vaste versies** uit `requirements-lock.txt`: pymc-marketing 1.5.0, PyMC 6.4.0, ArviZ 1.3.0, pymc-extras 0.16.0 en Python 3.12. Upgrade niet zonder akkoord, en draai na een upgrade de tests.
   - Op 2026-12-06 zijn alle 578 tests geslaagd op deze versies, ook de test die echt een model fit.
   - De naslag is geschreven voor oudere versies: `mmm-pymc-marketing-naslag` voor 1.1, de PyMC Labs-skills voor 1.2. Beide hebben bovenaan een waarschuwing; de lock in deze repository gaat voor. Controleer bij twijfel een functie met `help()` of `inspect.signature()` in de geïnstalleerde versie, niet in de naslag.
4. **Python-omgeving:** `.venv-mmm/bin/python` (de commando's lezen `$MMM_PYTHON`). Is die er niet, maak hem dan aan:
   `uv venv .venv-mmm --python 3.12 && uv pip install --python .venv-mmm/bin/python -r requirements-lock.txt -e .`
5. **Rekenwerk: eerst in Claude Code, Modal alleen als het niet past.** mmm-ai is gemaakt voor Claude Code op het web (claude.ai/code): alles draait in de sessie. Vóór elke fit draai je `python3 -I lib/mmm_ai/rekenkracht.py check --profiel P --runs N`.
   - `hier`: gewoon rekenen. `achtergrond`: op de achtergrond rekenen en vooraf zeggen hoeveel minuten het duurt.
   - `modal`: niet hier starten. Zeg duidelijk dat de sessie te weinig rekenkracht heeft en waarom (tijd, geheugen of schijf), en raad Modal aan: eenmalig `/mmm-modal-inrichten`, daarna `scripts/modal_fit.py`. Noem in één zin de lichtere alternatieven (lichter profiel, minder runs, minder regio's).
   - Stopt een fit door te weinig geheugen of tijd: `rekenkracht.py na-fout`. Raad Modal alleen aan als die dat zegt.
   - Start nooit een Modal-run zonder akkoord: het kost geld.
6. **Validatie:** het eindmodel fit je op álle data. Hoe betrouwbaar het is, toets je met time-slice cross-validation.
7. **Getallen:** noem alleen getallen die uit de uitvoer komen, altijd met hun interval (bijvoorbeeld het 90%-interval), en leg het interval uit in woorden (zie Communicatie, regel 5). Verzin geen getallen.
8. **Opslag:** samenvattingen gaan naar Supabase-project GEO, in tabellen met het voorvoegsel `website_mmm_` en herkenbare kolomnamen. Raak andere tabellen in GEO niet aan.
   - Eén model per klant. Lokaal in `mmm-projecten/<klant>/`; in Supabase de klant, de stappen, de afspraken (spec) en per run de controles en de uitkomsten per kanaal. Ruwe data en `model.nc` gaan niet naar Supabase.
   - Na elke poort: `projecten.py sql-opslaan` en de SQL via de Supabase-connector uitvoeren (zie `/mmm-starten`, stap 0 en 5).
   - **Begin van elke sessie:** laat in je eerste antwoord het overzicht van de gevonden modellen zien (lokaal plus `select * from website_mmm_overzicht();`) en vraag of de gebruiker verder wil met een model of een nieuw model wil maken voor een klant. De SessionStart-hook herinnert je hieraan.
9. **Demodata als toets:** de bekende ROAS is paid_search 2,0, social 3,5 en email 6,0. Een nieuwe opzet moet die waarden binnen de intervallen terugvinden.
10. **Geen geheimen in de repository.** Modal-tokens (`MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET`) en Supabase-sleutels horen alleen in de omgevingsinstellingen, nooit in git of in de chat.
11. **Resultaten en presentaties altijd als artifact.** Een resultatenrapport of presentatie voor anderen maak je altijd als Claude-artifact, niet alleen als Markdown- of PowerPoint-bestand.
   - Een presentatie maak je met het artifacttype Slides. Een rapport of resultatenoverzicht maak je als document- of dashboard-artifact.
   - Gebruik het ontwerpsysteem Meridian, tenzij de gebruiker iets anders kiest.
   - Een artifact is eerst alleen zichtbaar voor de gebruiker; delen doet de gebruiker zelf.
   - Zet bovenaan of op de titeldia of het fictieve proefdata of echte data is.
   - De Markdown-versie in `examples/` of `mmm-workspace/reports/` mag blijven als bron, maar het artifact is het eindproduct. Noem de link in het antwoord.

## PyMC Labs-richtlijnen

@.claude/rules/pymc-core.md
@.claude/rules/pymc-marketing.md

## Tests

```bash
.venv-mmm/bin/python -m pytest -q -m "not slow"   # snel, ~20 s
.venv-mmm/bin/python -m pytest -q -m slow         # fit echt een klein model
```
