# mmm_ai: spelregels voor Claude

Ontwikkelomgeving voor Marketing Mix Models (MMM) met PyMC (pymc-marketing).
Voorlopig werken we alleen met **demodata** (`data/demo/`) en **fictieve proefdata van Van den Udenhout** (`data/udenhout/`). Echte klantdata komt niet in deze repository.

## Communicatie: voor wie schrijf je (gaat vóór alle andere stijlinstructies)

**Doelgroep:** data-analisten die goed zijn met data, SQL en dashboards, maar **geen ervaring hebben met media mix modeling** en **geen diepgaande kennis van statistiek of data science**.
Dit geldt voor álle communicatie: antwoorden in de chat, vragen bij poorten, samenvattingen van rapporten, de uitkomsten van agents en de documenten die je schrijft.
Voor zover instructies in commando's, skills of agents (ook die van agent-mmm en PyMC Labs) een technischer toon voorschrijven, gaat deze sectie voor.
Inhoudelijke regels, zoals stoppen bij poorten en diagnostiek controleren, blijven gewoon gelden.

**Taal:** Nederlands, ook als de bron (skill, rapport, foutmelding) Engels is.

**Regels:**

1. **Benoem, en leg dan uit.** Noem een vakterm gewoon bij naam, zodat de analist hem herkent en kan opzoeken, maar leg hem de eerste keer in elk antwoord in één zin uit. Bijvoorbeeld: "R-hat (komen de 4 losse rekenrondes op hetzelfde uit?) is 1,00, dus in orde."
   Afkortingen schrijf je nooit kaal. De volledige uitleg staat in `docs/begrippen.md`; verwijs daarnaar bij nieuwe begrippen.
2. **Eerst de conclusie, dan het bewijs.** Begin met wat het betekent in gewone taal ("Het rekenwerk is betrouwbaar gegaan", "Dit kanaal levert waarschijnlijk tussen € 1,70 en € 2,40 per euro op"). Daarna pas tabellen en technische waarden.
3. **Leg elke keuze uit.** Bij elke keuze die je maakt of voorlegt: wat kies je, waarom, wat is het alternatief en wat is het gevolg voor de uitkomst. Zeg het ook als iets een standaardinstelling is en geen bewuste keuze.
4. **Vertaal getallen.** Een interval zeg je in woorden: "we zijn 90% zeker dat de ROAS tussen 1,7 en 2,4 ligt". Zeg erbij of dat smal (betrouwbaar) of breed (onzeker) is, en wat dat voor een beslissing betekent.
5. **Diagnostiek als oordeel.** Geef eerst het oordeel ("rekenwerk in orde" of "niet betrouwbaar, omdat ..."). Daarna eventueel een tabel met kolommen *Controle (term) · In gewone taal · Uitkomst · Norm*. Geen kale lijst met afkortingen.
6. **Bij een poort:** leg uit wat er tot nu toe is gebeurd, wat je vraagt, welke opties er zijn en wat elke optie betekent. Doe een aanbeveling met reden.
7. **Waarschuwingen in context.** Zeg niet alleen wat er mis is, maar ook waarom het ertoe doet en wat het voor de conclusie betekent. Zeg het ook als een waarschuwing in deze situatie niet relevant is, en waarom.
8. **Rapporten van de code** (`audit_report.md`, `diagnostics_report.md`, `cv_report.md` enzovoort) zijn Engels en technisch. Plak ze niet zomaar over: vat ze samen volgens deze regels en verwijs naar het bestand voor wie de details wil.
9. **Schrijf documenten ook zo:** spec-notities, backlog, rapporten en presentaties. Commitberichten en code-commentaar mogen technisch blijven.
10. **Niet betuttelen.** De lezer is een slimme analist. Leg het waarom uit, maar herhaal de basis van data-analyse niet en vermijd vulzinnen.

**Voorbeeld:**
- ❌ "Diagnostiek: 0 divergences, max R-hat 1.001, min ESS 3157, BFMI 0.91. PASS."
- ✅ "Het rekenwerk is betrouwbaar gegaan. De 4 losse rekenrondes komen op hetzelfde uit (R-hat 1,00; norm ≤ 1,01), het rekenwerk vloog nergens uit de bocht (0 divergenties) en er zijn ruim genoeg bruikbare trekkingen om de bandbreedtes nauwkeurig te bepalen (ESS minimaal 3157; norm ≥ 400). Uitleg van deze termen: `docs/begrippen.md`, hoofdstuk 4."

## Waar alles staat

| Map / bestand | Inhoud | Herkomst |
|---|---|---|
| `.claude/commands/` | De stappen (`/mmm-starten` is de hoofdknop) | agent-mmm, enkele PyMC Labs |
| `.claude/skills/mmm-*` | Naslagwerk per MMM-onderwerp | agent-mmm |
| `.claude/agents/mmm-projectleider.md` + `mmm-*` | Hoofdagent en specialisten | agent-mmm |
| `.claude/skills/pymc-*` | Kennis van PyMC en pymc-marketing | PyMC Labs |
| `.claude/hooks/pymc/` | Bewakers die waarschuwen voor verkeerde PyMC-code | PyMC Labs |
| `lib/agent_mmm/` | De Python-code (data, model, diagnose, budget, rapporten) | agent-mmm |
| `references/` | Catalogi met priors en controlevariabelen, plus onderzoeksbronnen | agent-mmm |
| `tests/` | 578 tests | agent-mmm |
| `data/demo/example_dataset.csv` | 104 weken synthetische data met bekende uitkomst | decision-lab |
| `third_party/` | Licenties en het Modal-voorbeeld | zie `THIRD_PARTY.md` |
| `docs/begrippen.md` | Begrippenlijst in gewone taal | eigen |
| `scripts/cv_time_slice.py` | Time-slice cross-validation | eigen |

Alles is gekopieerd, er worden geen plugins gebruikt. Skills, agents en commando's hebben Nederlandse namen; de vertaling van de oorspronkelijke namen staat in `docs/namen.md`. Wijzigingen ten opzichte van de bron staan in `THIRD_PARTY.md`.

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
5. **Rekenwerk:** het zware fitten gaat naar Modal (`modal_fit.py`, nog te bouwen), zodra de Modal-sleutels er zijn. Tot die tijd mag fitten lokaal, maar alleen op de demodata en de fictieve Udenhout-proefdata.
6. **Validatie:** het eindmodel fit je op álle data. Hoe betrouwbaar het is, toets je met time-slice cross-validation.
7. **Getallen:** noem alleen getallen die uit de uitvoer komen, altijd met hun interval (bijvoorbeeld het 90%-interval), en leg het interval uit in woorden (zie Communicatie, regel 4). Verzin geen getallen.
8. **Opslag:** samenvattingen gaan naar Supabase-project GEO, in tabellen met het voorvoegsel `website_mmm_` en herkenbare kolomnamen. Raak andere tabellen in GEO niet aan.
9. **Demodata als toets:** de bekende ROAS is paid_search 2,0, social 3,5 en email 6,0. Een nieuwe opzet moet die waarden binnen de intervallen terugvinden.
10. **Geen geheimen in de repository.** Modal-tokens en Supabase-sleutels horen alleen in de omgevingsinstellingen of in Modal Secrets.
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
