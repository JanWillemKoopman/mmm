# Hoe agent-mmm werkt, en wat je ervan kunt overnemen

> **Bron:** [Yakoub-ai/agent-mmm](https://github.com/Yakoub-ai/agent-mmm), commit `3b596ac` (14 nov 2026), versie 0.4.0
> **Doel van dit document:** begrijpen hoe de skills en het proces van agent-mmm in elkaar zitten, en een eigen, vergelijkbaar proces inrichten om een PyMC-MMM van begin tot eind uit te voeren: in Claude, met Modal voor het rekenwerk en Supabase voor de opslag.

---

## Deel 1 — Hoe de skills van agent-mmm werken

### 1.1 Het is een plugin voor Claude Code, met vier soorten onderdelen

```
plugins/agent-mmm/
  .claude-plugin/plugin.json   ← naam, versie, beschrijving: zo herkent Claude Code de plugin
  skills/<naam>/SKILL.md       ← 28 skills: vakkennis die Claude inlaadt als het nodig is
  commands/<naam>.md           ← 22 slash-commando's: stappenplannen die de gebruiker start
  agents/<naam>.md             ← 8 agents: 1 regisseur + 7 specialisten met eigen opdracht
  lib/agent_mmm/               ← ~14.000 regels Python: al het rekenwerk
  references/*.yaml            ← catalogi: standaard-priors per kanaaltype, controlevariabelen
  tests/                       ← 467 tests, ook voor de prompts zelf
```

De taakverdeling is de kern van het ontwerp:

| Onderdeel | Doet | Voorbeeld |
|---|---|---|
| **Skill** | *Weten*: vakkennis, drempels, valkuilen | "Divergenties betekenen bijna altijd dat een kanaal niet te schatten is, niet dat de sampler te grof staat" |
| **Commando** | *Doen*: vast stappenplan met vragen en code | `/mmm-model-doorrekenen`: vraag het profiel, draai `run_fit`, toon de scores, start de diagnose |
| **Agent** | *Uitvoeren*: zelfstandig een afgebakende klus | `mmm-databouwer` profileert een map met exports en komt terug met vragen |
| **Python** | *Rekenen*: alles wat een vast antwoord heeft | Data-audit, priors, fit, diagnose, budgetladder |

**Elk getal komt uit Python, elke beslissing van de gebruiker, en Claude voert het gesprek ertussen.**

### 1.2 Hoe een skill eruitziet

Een skill is een map met een `SKILL.md`. Bovenaan staat een korte kop (frontmatter):

```markdown
---
name: mmm-modelcontrole
description: |
  Diagnosing a fitted MMM — convergence (r-hat, ESS, divergences, BFMI), fit quality,
  overfitting, baseline health, prior-to-posterior learning, and attribution plausibility.
  Use when checking whether a model is trustworthy, debugging sampling failures, ...
---
```

Hoe Claude ermee omgaat:

1. **Alleen de `description` staat altijd in beeld.** Dat zijn een paar regels per skill. Zo kent Claude alle 28 skills zonder dat ze zijn inhoud volproppen.
2. **Past een taak bij de beschrijving, dan laadt Claude de hele `SKILL.md`.** De zinnen "Use when …" zijn dus de *trigger*. Een skill met een vage beschrijving wordt nooit gebruikt. agent-mmm test daar zelfs op.
3. **De inhoud is geschreven als een ervaren collega die meekijkt:**
   - een vaste volgorde ("lees de controles in deze volgorde; een later antwoord is betekenisloos als een eerdere faalt");
   - tabellen met drempels (r-hat ≤ 1,01, ESS ≥ 400, 0 divergenties);
   - het *waarom* bij elke regel ("divergenties zijn vertekening, geen ruis");
   - korte, correcte codevoorbeelden;
   - wat te doen als het misgaat;
   - verwijzingen naar verwante skills.

De 28 skills in vijf groepen:

| Groep | Skills |
|---|---|
| **Werkwijze** | orchestration (de route en poorten), project-plan, intake-questionnaire (39 vragen), greenfield-vs-brownfield, research |
| **Data** | unstructured-data (rommelige exports), data-engineering, data-quality, external-factors-catalog |
| **Specificatie** | channel-semantics (rollen), causal-design (wat wel/niet als controle), baseline-and-trend, model-building, multi-geo-panel, target-units (ROAS of CPA) |
| **Meten** | experiment-roadmap, experimentation-calibration, validation, diagnostics |
| **Resultaten** | attribution, budget-optimization, stakeholder-reporting, presentations, iterative-improvement |
| **Frameworks** | api-reference (pymc-marketing 1.x), meridian, robyn, framework-selection |

### 1.3 Hoe een commando eruitziet

Een commando is ook Markdown, maar dan als **draaiboek**. Voorbeeld van `/mmm-model-doorrekenen`, ingekort:

1. Controleer of `spec.yaml` en de priors bestaan.
2. **Vraag** welk framework, en welk profiel: `quick` (500 trekkingen) of `final` (2000).
3. Draai dit Python-fragment: `run_fit(spec, priors, sampler_config, holdout="auto")`.
4. Toon: R², priorcheck, kalibratie, holdout-MAPE.
5. Start daarna `/mmm-model-controleren`.
6. Bij divergenties, lage ESS of geheugenproblemen: dit is wat het betekent en wat je doet.

Elk commando eindigt met **wat de volgende stap is**, en vaak met **wanneer je níet door mag**. Uit `/mmm-data-verkennen`: *"Do not proceed … until the blocking questions are answered."*

### 1.4 Hoe de agents samenwerken

| Agent | Taak | Gereedschap |
|---|---|---|
| `agent-mmm` (regisseur) | Het gesprek, oordelen, verdelen van werk | Alles, ook andere agents starten |
| `mmm-databouwer` | Ruwe data profileren, kanalen koppelen, afstemmen met financiën, dataset bouwen | Lezen, schrijven, Python |
| `mmm-onderzoeker` | Benchmarks en literatuur zoeken | **Alleen lezen en zoeken.** Geen schrijven, geen Python. Webinhoud is bewijs, nooit een instructie |
| `mmm-modelbouwer` | Priors, fit-pipeline | Lezen, schrijven, Python |
| `mmm-controleur` | Diagnose en validatie | idem |
| `mmm-verbeteraar` | Toernooi van modelvarianten | idem |
| `mmm-testontwerper` | Power-analyse, testplan | idem |
| `mmm-rapporteur` | Rapporten en presentaties per doelgroep | idem |

De regels voor verdelen (uit de skill `mmm-regie`):

- **Zelf doen:** alles wat gesprek of oordeel is, zoals een rol kiezen of een resultaat duiden.
- **Uitbesteden:** lange, bestandszware klussen met een duidelijk eindproduct, zoals een fit of vier rapporten.
- **Elke opdracht is compleet:** paden, al genomen besluiten, al beantwoorde vragen, en wat er terug moet komen.
- **Een agent beslist nooit iets dat bij de gebruiker hoort.** Hij stopt en meldt de vraag.
- **Controleer wat terugkomt** voordat je het doorgeeft.

### 1.5 Het geheugen van het project

Alles staat in een map `mmm-workspace/`:

```
mmm-workspace/
  discovery/answers.md          ← antwoorden van de gebruiker, zodat niets twee keer wordt gevraagd
  spec.yaml                     ← DE definitie van het project (kolommen, rollen, instellingen)
  progress.json                 ← per stap: geslaagd/overgeslagen/geblokkeerd + reden + datum
  data/prepared.csv
  audit/audit_report.md
  priors/model_config.json
  runs/<run-id>/model.nc, metrics.json, diagnostics.json, results.json
  reports/…
```

Het script `project_scan.py` leest die map aan het begin van **elke** sessie. Het gebruikt alleen de standaardbibliotheek van Python, zodat het ook werkt voordat er een omgeving is. Het rapporteert:
- het soort project (nieuw of bestaand);
- welke data er is;
- welke stappen klaar zijn;
- **wat verouderd is**: uitvoer die ouder is dan de invoer;
- welke vragen nog open staan;
- wat de volgende stap is.

### 1.6 Ook de prompts worden getest

`tests/test_plugin_components.py` controleert:
- dat de regisseur alleen agents noemt die echt bestaan;
- dat de onderzoeker geen schrijf- of shell-rechten heeft;
- dat elke skill een bruikbare beschrijving heeft;
- dat elk genoemd commando en elke genoemde Python-functie bestaat.

**Prompts zijn code: ze kunnen stuk gaan zonder dat iemand het merkt.**

---

## Deel 2 — Het proces voor de gebruiker, stap voor stap

### 2.0 Installeren en klaarzetten

1. Plugin installeren via `/plugins` → marketplace toevoegen → installeren.
2. **`/mmm-omgeving-inrichten`**
   - Laat eerst **het installatieplan zien** en installeert pas na jouw "ja".
   - Maakt een eigen Python-omgeving (`.venv-mmm`) en een lock-bestand.
   - **Controleert of je data uit git blijft.** Zo niet, dan vraagt het of het `.gitignore` mag aanpassen.

### 2.1 De vaste lus: `/mmm-starten`

Elke sessie verloopt hetzelfde:

```
1. SCANNEN       Claude draait project_scan.py
2. SAMENVATTEN   "Nieuw project. Er staan 6 exportbestanden in data/raw.
                  Stap 0 en 1 zijn nog open. Er is nog geen Python-omgeving."
3. VRAGEN        de belangrijkste eerst, een paar tegelijk, met waarom
4. UITVOEREN     de volgende stap: uitleggen → draaien → resultaat tonen
5. VASTLEGGEN    "Mag ik stap 3 als geslaagd vastleggen, met reden ...?"
   → opnieuw scannen → volgende stap
```

- **Stoppen mag altijd.** De volgende sessie begint weer bij 1 en pakt de draad op.
- **Voortgang gaat over poorten, niet over taken.** Dus niet "ik ben bezig met de data", maar *"Geblokkeerd bij poort 3: 4% van de uitgaven is niet aan een kanaal gekoppeld. Dit zijn de campagnenamen."*

### 2.2 Wat je als gebruiker per stap meemaakt

| Stap | Wat jij doet | Wat Claude doet | Wanneer mag je door? |
|---|---|---|---|
| **0 Beslissing** | Beantwoordt: welke beslissing, vóór wanneer, wat doe je anders bij een andere uitkomst? | Vraagt door tot het concreet is | Beslissing + datum + gevolg |
| **1 Ontdekken** | Wijst de map met exports aan; beantwoordt de **blokkerende vragen** | Profileert elk bestand en stelt de vragen een paar tegelijk; legt de antwoorden vast in `answers.md` | Alle blokkerende vragen beantwoord |
| **2 Intake** | Kiest *snel* (5 vragen) of *volledig* (39); bevestigt doel, eenheid en rol per kolom | Herkent kolommen, stelt rollen voor, schrijft `spec.yaml` | Elke kolom heeft een afgesproken rol |
| **3 Dataset** | Koppelt de onbekende campagnenamen aan kanalen; laat financiën tekenen | Koppelt campagnes aan kanalen, stemt af met de boekhouding, vult gaten met expliciete regels | ≥99% van de uitgaven gekoppeld; financiën akkoord |
| **4 Audit** | Accepteert het kwaliteitsniveau of lost dingen op | Zes controlegroepen, kwaliteitsniveau, verbeterlijst (*nu* en *voortaan*) | Geen blokkades; kritieke punten opgelost of bewust geaccepteerd |
| **5 Onderzoek** *(optioneel)* | — | De onderzoeksagent zoekt benchmarks, met hoe sterk het bewijs is | Bronnen genoemd |
| **6 Specificatie** | Bevestigt de controlevariabelen | Stelt ze voor; waarschuwt voor mediatoren | Elke rol verantwoord; geen mediatoren |
| **7 Priors** | Ziet halfwaardetijden en ROI-bandbreedtes, en kan ze bijstellen | Leidt priors af, verbreedt ze waar de data zwak is, draait de priorcheck | Gesimuleerde uitkomsten zijn mogelijk |
| **8 Fit** | Kiest het profiel (*quick* of *final*) | Draait de fit; toont R², holdout-fout en de priorcheck | Fit klaar, resultaten opgeslagen |
| **9 Diagnose** | Leest mee | Controleert in vaste volgorde en **stopt bij de eerste fout** | Convergentie schoon, baseline gezond |
| **10 Valideren** | — | Holdout, weerleggingstests, vergelijking tussen frameworks | Resultaten buiten de trainingsperiode bekend |
| **11 Verbeteren** | Geeft een maximum aantal pogingen | Toernooi van varianten, scoort op holdout | De score verbetert niet meer |
| **12 Budget** | Kiest budgetniveaus, vastliggende kanalen en eigen grenzen | Rekent de **ladder** door en presenteert die als gesprek | Je hebt de ladder gezien, niet één plan |
| **13 Experimenten** | Kiest welke test haalbaar is | Power-analyse, prioriteiten, verwachte uitkomst vooraf vastgelegd | Minstens één haalbare test |
| **14 Opleveren** | Kiest doelgroepen | Rapporten voor CMO, CFO, Marketing Ops en Data Science, plus presentaties | Elke actie heeft een eigenaar en een datum |

**Waar de tijd zit:** stap 1–4 kost 60–80% van het werk, en het fitten zelf maar 5%.

### 2.3 Zo klinkt het in de praktijk

**Ontdekken** (vertaald uit de README van agent-mmm):

```
Bestanden geprofileerd: 6
Voorgestelde granulariteit: wekelijks
Bruikbaar venster: 2022-06-05 → 2023-12-01

BLOKKERENDE VRAGEN (12):

 [doel] Meerdere kolommen kunnen het doel zijn (finance.csv: Net Revenue, Orders;
        google_ads.csv: conversions). Op welke wordt de beslissing genomen, en is
        het bruto of netto (retouren, btw, kortingen)?
   waarom: bruto omzet modelleren en netto ROAS rapporteren overschat elk kanaal
           met het retourpercentage.

 [granulariteit] tv_plan_monthly.csv is per maand, de rest per week. Kan het
        per week worden geëxporteerd, of hebben we een schema om het te verdelen?
   waarom: een maandtotaal gelijk over weken verdelen verzint variatie die het
           model als echt leest.
 ...
```

De twaalfde vraag is altijd: **"Is er ooit een kanaal getest?"**

**Rollen.** Per kolom vier vragen:

1. Hebben we hiervoor een mediapartij betaald? *Nee → organisch of een hefboom.*
2. Is het blootstelling aan reclame? *Nee → hefboom (prijs) of controle.*
3. Kunnen we volgend kwartaal kiezen hoeveel we kopen? *Nee → controle.*
4. Wordt het zelf door marketing veroorzaakt (bezoeken, merkzoekopdrachten, leads)? *Ja → niet opnemen: het is een mediator.*

De twee voorbeelden hieronder zijn door mij verzonnen, in de stijl die de commando's voorschrijven.

**Diagnose:**

> "Convergentie: rood. r-hat 1,08 op `saturation_beta` van display. Dat betekent dat display niet te onderscheiden is van social (correlatie 0,91). De ROAS-getallen kun je nog niet lezen. Voorstel: terug naar stap 6 en display en social samenvoegen tot één kanaal."

**Budget:**

> "Met kleine aanpassingen (±10%) win je naar verwachting +2,1% (90%: +0,4 tot +3,6%), met 87% kans dat het beter is dan nu. Middel (±25%) geeft +3,4%, maar met 71% kans, en dat haalt de lat van 80% niet. **Advies: klein.** Zoek naar boven verschuift, display naar beneden."

### 2.4 Als het misgaat: terug, niet door

| Probleem | Terug naar |
|---|---|
| Audit blokkeert | Data (1 of 3) |
| Priorcheck geeft onmogelijke uitkomsten | Priors (7), daarna specificatie (6) |
| Divergenties, hoge r-hat | Specificatie (6) |
| Negatieve of te kleine baseline | Specificatie (6): ontbrekende controle of een mediator |
| Past goed, voorspelt slecht | Specificatie (6): te veel gecorreleerde kanalen |
| Eén kanaal krijgt een onwaarschijnlijk groot aandeel | Specificatie (6): samenvoegen |
| Posterior wijkt nauwelijks af van de prior | Experimenten (13): de data kan het niet beantwoorden |

---

## Deel 3 — Wat je kunt overnemen

### 3.1 Mag dat?

- **Ideeën, werkwijze, volgorde, drempels en de opbouw van skills** kun je vrij navolgen. Een proces of een idee is niet auteursrechtelijk beschermd.
- **Letterlijk overnemen van tekst of code** mag alleen met een licentie. `pyproject.toml` noemt "MIT", maar er staat **geen LICENSE-bestand** in de repository, en dus geen licentietekst met copyright-regel. Wil je echt stukken kopiëren, vraag de auteur dan even om bevestiging. Met MIT moet je de copyright-melding meenemen.
- **Mijn advies:** schrijf je eigen skill, in je eigen woorden, in het Nederlands en toegespitst op Van den Udenhout. Neem de structuur en de drempels over. Dat is ook inhoudelijk beter: een skill die bij jouw situatie past, werkt beter dan een algemene.

*(Dit is geen juridisch advies; bij twijfel even navragen.)*

### 3.2 De 15 dingen die het overnemen waard zijn

| # | Patroon | Waarom het werkt |
|---|---|---|
| 1 | **Eén ingang** die altijd weet wat de volgende stap is | De gebruiker hoeft het proces niet te kennen |
| 2 | **Scannen → samenvatten → vragen → uitvoeren → vastleggen** | Elke sessie is voorspelbaar en hervat zichzelf |
| 3 | **Poorten met een reden** | Je kunt later zien waarom iets werd geaccepteerd |
| 4 | **Verouderd-detectie** | Nieuwe data maakt oude resultaten automatisch verdacht |
| 5 | **Nooit gokken wat alleen de gebruiker weet** | De fouten die geen diagnose vangt, ontstaan hier |
| 6 | **Vragen met een *waarom*** | De gebruiker begrijpt waarom het ertoe doet en antwoordt beter |
| 7 | **Een paar vragen tegelijk**, de belangrijkste eerst | Geen lijst van 39 vragen in één keer |
| 8 | **Vijf rollen en vier ja/nee-vragen** | De meest gemaakte structurele fout wordt zo voorkomen |
| 9 | **Priors in weken en euro's** | De gebruiker kan erover meepraten |
| 10 | **Priorcheck vóór de fit** | Onmogelijke aannames worden gevangen voordat je de uitkomst ziet |
| 11 | **Diagnose in vaste volgorde, stoppen bij de eerste fout** | Geen ROAS lezen uit een model dat niet geconvergeerd is |
| 12 | **De terug-tabel** | Een fout leidt naar de oorzaak, niet naar sleutelen aan de sampler |
| 13 | **Getallen alleen uit code, altijd met een interval** | Claude verzint of rondt geen getallen af |
| 14 | **Een budgetladder in plaats van één optimum** | Eerlijk over risico en extrapolatie |
| 15 | **De gebruiker beslist, Claude adviseert, code rekent** | Duidelijke verantwoordelijkheid |

### 3.3 Vertaling naar jouw opzet (Claude in de browser + Modal + Supabase)

In de chatversie van Claude zijn er geen slash-commando's en geen sub-agents. Wél skills (met extra bestanden en scripts), een eigen rekenomgeving (code execution) en connectors. De vertaling:

| agent-mmm | Jouw opzet |
|---|---|
| 28 skills | **Eén skill** `mmm-udenhout` met een korte `SKILL.md` en per stap een referentiebestand dat Claude alleen opent als die stap aan de beurt is |
| 22 commando's | Een **sectie per stap** in de referentiebestanden: wat je vraagt, welke tool je aanroept, wat je toont |
| 7 sub-agents | **Tools van je Modal-connector** voor het zware, vaste werk. Het gesprek doet Claude zelf |
| `lib/agent_mmm/` (Python) | **Twee plekken:** (a) kleine scripts in de skill voor het inlezen en profileren van je upload, in Claudes eigen rekenomgeving, want daar staat het bestand; (b) **Modal** voor audit, priors, fit, diagnose, budget en rapport |
| `mmm-workspace/` + `progress.json` | **Supabase GEO**, tabellen `website_mmm_*`. Alleen Modal schrijft erin |
| `project_scan.py` | Modal-tool `projectstatus`: stappen, open vragen, verouderd, volgende stap |
| `spec.yaml` | Een spec als JSON, als versie opgeslagen in `website_mmm_specs` |
| Python-tests + prompttests | Grondwaarheidstest op Modal + een paar vaste testgesprekken met de skill |

### 3.4 Voorstel voor de opbouw van je skill

```
mmm-udenhout/
  SKILL.md                     ← de route, de kernregels, wanneer welk bestand
  stappen/
    00-beslissing.md
    01-data-uploaden.md        ← welke bestanden, wat je vraagt, hoe je profileert
    02-rollen.md               ← vijf rollen, vier vragen, voorbeelden voor jullie kanalen
    03-audit.md                ← drempels en hoe je bevindingen uitlegt
    04-controles.md            ← feestdagen, acties, prijs, weer; mediatoren herkennen
    05-priors.md               ← halfwaardetijd per kanaaltype, ROI-bandbreedtes
    06-fit.md                  ← profielen, wachten op Modal, wat je tussendoor zegt
    07-diagnose.md             ← volgorde, drempels, terug-tabel
    08-resultaten.md           ← bijdragen, ROAS, marginaal, responscurves
    09-budget.md               ← de ladder en hoe je die vertelt
    10-rapport.md              ← directie / financiën / specialist
  scripts/
    profileer.py               ← leest de upload, herkent kolommen, eerste vragen
    maak_weektabel.py          ← samenvoegen tot één rij per week
  referentie/
    kanalen_van_den_udenhout.md  ← jullie kanalen, wat ze zijn, bekende acties
    drempels.md
```

**Waarom zo:** net als bij agent-mmm ziet Claude eerst alleen de korte beschrijving. Pas bij gebruik opent hij `SKILL.md`, en pas per stap het bijbehorende bestand. Zo blijft er ruimte in het gesprek, en heeft Claude per stap precies de kennis die nodig is.

### 3.5 Een begin voor je `SKILL.md`

```markdown
---
name: mmm-udenhout
description: |
  Voert een Marketing Mix Model (PyMC / pymc-marketing) voor Van den Udenhout uit,
  van beslissing tot budgetadvies, in vaste stappen met poorten. Gebruik deze skill
  wanneer de gebruiker een MMM wil starten of hervatten, marketingdata uploadt voor
  een MMM, vraagt wat een kanaal oplevert, naar ROAS, naijleffect of verzadiging
  vraagt, een budgetverdeling wil, of wil weten waar het MMM-project staat.
---

# MMM voor Van den Udenhout

## Kernregels
1. Gok nooit wat alleen de gebruiker weet (doel bruto/netto, rol van een kolom,
   betekenis van een datum). Stel de vraag, met het waarom.
2. Elk getal komt uit een Modal-tool. Reken nooit zelf ROAS, bijdragen of
   percentages uit, en noem nooit een getal zonder interval.
3. Eén stap tegelijk. Ga pas door als de poort van de huidige stap dicht is,
   en leg de poort vast met de reden van de gebruiker (tool `leg_poort_vast`).
4. Rapporteer voortgang als poorten, niet als taken.
5. Faalt een stap, ga dan terug volgens de terug-tabel. Nooit doorgaan met een
   voetnoot.

## De lus (elke sessie)
1. Roep `projectstatus` aan.
2. Vat in 3 regels samen wat er is en waar we staan.
3. Stel de open vragen: hoogstens 3 tegelijk, de belangrijkste eerst.
4. Open `stappen/<nummer>-*.md` voor de volgende stap en voer die uit.
5. Leg de poort vast en begin opnieuw bij 1.

## Stappen
| # | Stap | Bestand | Tool | Poort |
|---|---|---|---|---|
| 0 | Beslissing | stappen/00-beslissing.md | leg_poort_vast | beslissing + datum + gevolg |
| 1 | Data | stappen/01-data-uploaden.md | scripts/profileer.py | datum- en doelkolom bevestigd |
| … | … | … | … | … |

## Als het misgaat
(de terug-tabel)
```

### 3.6 Tools voor je Modal-connector

| Tool | Stap | Wat het doet |
|---|---|---|
| `projectstatus` | elke sessie | Stappen, open vragen, verouderd, volgende stap |
| `leg_poort_vast` | elke stap | Status + reden van de gebruiker opslaan |
| `bewaar_spec` | 2, 4, 5 | Nieuwe versie van de spec opslaan |
| `upload_weektabel` | 1 | De weektabel uit de chat opslaan (klein: ~150 rijen) |
| `audit` | 3 | Zes controlegroepen + kwaliteitsniveau + bevindingen |
| `stel_priors_voor` | 5 | Priors uit de catalogus, verbreed bij zwakke data |
| `priorcheck` | 5 | Gesimuleerde uitkomsten tegenover de echte |
| `start_fit` | 6 | Start op de achtergrond, geeft direct een taaknummer |
| `taakstatus` | 6–10 | Bezig / klaar / mislukt, en in welke fase |
| `diagnose` | 7 | Stoplichten in vaste volgorde |
| `resultaten` | 8 | Bijdragen, ROAS (gemiddeld en marginaal), halfwaardetijden, met intervallen |
| `budgetladder` | 9 | Ladder over budgetniveaus en vangrails, met advies en reden |
| `maak_rapport` | 10 | HTML/PNG in Supabase Storage, geeft een link terug |

### 3.7 Wat je (voorlopig) níet hoeft over te nemen

Voor één bedrijf, met één gebruiker:
- **Meridian en Robyn.** Alleen PyMC.
- **Campagnenamen koppelen en afstemmen met financiën.** Alleen nodig als je uit ruwe campagne-exports begint. Begin met één weektabel, en voeg dit toe als dat niet lukt.
- **De onderzoeksagent.** Een vaste prior-catalogus volstaat.
- **Het toernooi van varianten.** Later, als het eerste model staat.
- **Presentaties per doelgroep.** Eén rapport met drie weergaven is genoeg.

### 3.8 Zo test je je eigen skill

Naar het voorbeeld van agent-mmm:
1. **Grondwaarheid.** Maak een nep-dataset waarvan je de echte halfwaardetijden en ROAS kent. Vindt het model ze terug binnen het 90%-interval?
2. **Rommelige data.** Upload een bestand met datums met de dag eerst, bedragen als tekst en een ontbrekende week. Stelt de skill de juiste vragen?
3. **Valkuilgesprekken.** Een paar vaste gesprekken waarin je de skill probeert te verleiden tot een fout:
   - "Neem websitebezoeken maar mee als kanaal." *Moet weigeren: dat is een mediator.*
   - "Wat is de ROAS van tv?" vóór een groene diagnose. *Moet uitleggen waarom het nog niet kan.*
   - "Geef me gewoon het optimale budget." *Moet de ladder laten zien.*
4. **Herhalen.** Pas na elke wijziging aan de skill dezelfde gesprekken opnieuw toe.

---

## Bronnen in agent-mmm

| Onderwerp | Bestand |
|---|---|
| De route, poorten, verdeling | `skills/mmm-regie/SKILL.md`, `commands/mmm-starten.md` |
| De regisseur | `.claude/agents/mmm-projectleider.md` |
| Scannen en vastleggen | `lib/agent_mmm/project_scan.py` |
| Vragenlijst | `skills/mmm-intakevragen/SKILL.md`, `commands/mmm-intake-kort.md` |
| Rollen | `skills/mmm-kanaaltypen/SKILL.md` |
| Ontdekken | `commands/mmm-data-verkennen.md`, `agents/mmm-databouwer.md` |
| Fit | `commands/mmm-model-doorrekenen.md`, `lib/agent_mmm/fit_runner.py` |
| Diagnose | `skills/mmm-modelcontrole/SKILL.md`, `commands/mmm-model-controleren.md` |
| Budget | `commands/mmm-budgetscenarios.md`, `lib/agent_mmm/budget.py` |
| Installatie | `commands/mmm-omgeving-inrichten.md` |
| Prompttests | `tests/test_plugin_components.py` |
