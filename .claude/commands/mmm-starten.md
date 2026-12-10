---
description: Het ene commando voor een MMM-project. Scant het project (greenfield of brownfield, omgeving, data, bestaande modellen, voortgang), stelt de vragen die alleen jij kunt beantwoorden, en doorloopt daarna stap voor stap elke fase (verkennen, data, audit, modelleren, diagnose, experimenten en opleveren), stopt bij elke poort en gaat verder waar je bleef.
---

# MMM starten

Het ene startpunt. Gebruik het voor een nieuw project, een bestaand project, of om verder te gaan
waar de vorige sessie stopte. **Het is bewust te onderbreken**: de meeste poorten zijn gesprekken,
en een pipeline die zonder stoppen tot het eind loopt, heeft vrijwel zeker gegokt.

Laad eerst `mmm-regie`.

## Hoe je met de gebruiker praat (mmm_ai: gaat boven elke toonaanwijzing hieronder)

De gebruiker is nieuw in MMM. Volg "Communicatie: MMM voor beginners" in `CLAUDE.md` precies:

* **Elk bericht** begint met `**Stap N van 14 – <naam>**` en eindigt met `**Volgende stap:** M – <naam>`.
  Neem beide namen uit de scanregel `**Voor de gebruiker:**` (de stapnamen staan als `SIMPEL` in
  `lib/mmm_ai/project_scan.py`; dezelfde lijst staat in `docs/stappenplan.md`). Laat de gebruiker
  nooit de interne fasetitels hieronder zien.
* **Kort en simpel:** wat ik deed (1 zin), wat het betekent (1 tot 3 zinnen), wat ik van je nodig
  heb (een vraag, hoogstens 3 opties met een advies, of "niets"). Ongeveer 120 woorden.
* **Tijdens het werk:** schrijf niets, of één korte gewone zin als dat de gebruiker helpt
  ("Ik controleer nu of er weken ontbreken."). Geen lijsten met technische handelingen tussendoor.
  Schrijf ook elke omschrijving van een actie die de gebruiker ziet in gewoon Nederlands.
* **Poorten leg je uit in termen van de gebruiker:** wat de stap controleert en waarom dat ertoe
  doet voor de budgetbeslissing, niet hoe de poort hieronder is gedefinieerd.

## De lus

### 0. Kies het project: één model per klant

**Eerst de setup.** Ontbreekt `.venv-mmm`, of staat er in `mmm-instellingen.json` geen
`setup_klaar_op`, dan is de setup nooit gedaan: draai eerst `/mmm-setup`
(`.claude/commands/mmm-setup.md`) en kom dan hier terug.

Elke klant heeft een eigen map `mmm-projecten/<slug>/`; `mmm-workspace` is een link naar het
actieve project, dus alles hieronder leest en schrijft in het actieve project. Heeft de gebruiker
Supabase gekoppeld in `/mmm-setup`, dan staan samenvattingen van alle projecten ook in diens eigen
Supabase-project (tabellen `mmm_*`), zodat ze een nieuwe sessie overleven.
`python3 -I lib/mmm_ai/projecten.py instellingen` laat zien of Supabase aan staat en welk project-id je
gebruikt.

1. Laat het overzicht zien (de SessionStart-hook `.claude/hooks/mmm_sessiestart.py` vraagt hierom
   bij het eerste antwoord; doe het hier als het in deze sessie nog niet is gebeurd):
   * lokaal: `python3 -I lib/mmm_ai/projecten.py lijst`
   * Supabase, alleen als het aan staat (Supabase-connector, `execute_sql`, het project-id uit
     `instellingen`): `select * from mmm_overzicht();`
2. Vraag: verder met een van deze modellen, of een nieuw model voor een klant? Hoogstens 3
   opties, advies voorop. Wacht op het antwoord.
3. Dan, naar het antwoord:
   * **Bestaand, lokaal:** `python3 -I lib/mmm_ai/projecten.py open SLUG`
   * **Bestaand, alleen in Supabase** (nieuwe sessie, map weg): draai
     `select mmm_ophalen('SLUG');` via de connector, schrijf het JSON-resultaat naar
     `mmm-projecten/SLUG.bundel.json`, draai `python3 -I lib/mmm_ai/projecten.py herstel
     mmm-projecten/SLUG.bundel.json` en verwijder dat bestand daarna. De data en `model.nc`
     staan niet in Supabase: zeg dat de gebruiker in één zin (zie `HERSTELD.md`) en vraag om de
     data vóór elke stap die het model nodig heeft.
   * **Nieuw:** vraag de naam van de klant en of de data fictief, demo of echt is, en draai dan
     `python3 -I lib/mmm_ai/projecten.py nieuw --klant "NAAM" --soort fictief|demo|echt`.
     Echte klantdata gaat nooit in git (`mmm-projecten/` wordt genegeerd).
   * **Oude losse map `mmm-workspace/`** (de lijst meldt dat): vraag de naam van de klant en draai
     `python3 -I lib/mmm_ai/projecten.py migreer --klant "NAAM" --soort ...`.

### 1. Scannen: altijd eerst, elke sessie

```bash
python3 -I "$(git rev-parse --show-toplevel)/lib/mmm_ai/project_scan.py" scan
```

Alleen-lezen. Meldt het soort project (greenfield/brownfield, met bewijs), de omgevingen, de
databestanden met hun kolommen, bestaande modelcode en -bestanden, de status van elke fase,
verouderde uitvoer, vragen voor de gebruiker en de volgende fase.

### 2. Begrijpen: samenvatten vóór het handelen

* **Nieuw project** (scan: `**Nieuw project:** ja`): laat de welkomsttekst uit
  `docs/stappenplan.md` (onderdeel "Welkomsttekst") bijna letterlijk zien: de korte uitleg van
  wat een MMM is, de 5 delen en 15 stappen. Begin daarna met fase 0 en de eerste vraag daarvan.
  Laat dit één keer per project zien, nooit bij het voortzetten.
* **Verder gaan** (scan: `nee`): geen uitleg van het proces. Eén of twee zinnen: waar we zijn,
  wat het laatst is gedaan, wat nu komt, in de berichtvorm hierboven.

Lees bij **brownfield** de bestaande modelcode en -bestanden voordat je iets voorstelt, en laad
`mmm-nieuw-of-bestaand`. Vertel de gebruiker alleen wat er voor hem verandert.

### 3. Vragen: de vragen uit de scan, een paar tegelijk

Stel de vragen uit de scan, de belangrijkste eerst (veiligheid en beslissing vóór data). Voeg
alleen eigen vragen toe als het antwoord verandert wat je daarna doet. Gok nooit een antwoord dat
bij de gebruiker hoort. Leg beslissingen die een poort sluiten vast (stap 5).

### 4. Uitvoeren: de volgende fase

Werk aan de fase waar de scan naar wijst (tabel hieronder): leg uit wat je gaat doen, draai het
commando of zet de sub-agent in, en laat de uitkomst zien. Alles wat software installeert,
bestanden van de gebruiker buiten `mmm-workspace/` verandert, of de spec verandert, vraagt eerst
akkoord van de gebruiker.

### 5. De poort vastleggen: zodat de volgende sessie verder kan

Houdt de poort stand, of besluit de gebruiker hem over te slaan of te accepteren, leg dat dan vast
met de reden van de gebruiker:

```bash
python3 -I "$(git rev-parse --show-toplevel)/lib/mmm_ai/project_scan.py" record --stage N --status passed --note "REASON"
```

De status is `passed`, `skipped` (niet nodig, bijvoorbeeld fase 1 en 3 als de gebruiker al een
tabel heeft die klaar is voor het model) of `blocked` (zeg wat hem vrijmaakt). Leg alleen vast
waar de gebruiker mee akkoord ging. Een vastgelegde poort gaat vanzelf weer open als **verouderd**
als zijn invoer later verandert.

Sla daarna de samenvatting op in Supabase, zodat de volgende sessie (of een collega) de voortgang
ziet:

```bash
python3 -I lib/mmm_ai/projecten.py sql-opslaan --kort   # steps only: after most gates
python3 -I lib/mmm_ai/projecten.py sql-opslaan          # with spec and runs: after stages 2, 8-12 and 14
```

Staat Supabase uit, dan print het commando een regel commentaar die dat zegt: sla dit dan over. Voer
anders de getoonde SQL ongewijzigd uit via de Supabase-connector (`execute_sql`, op het project-id dat
het print). Hij raakt alleen tabellen `mmm_*`. Ontbreekt de connector of gaat het fout, zeg dat dan in één
zin en ga door; lokaal gaat niets verloren. Noem dit opslaan verder niet tegen de gebruiker.

Scan daarna opnieuw en ga door. Meld de voortgang **per stap, niet per taak**, in gewone taal:
"Stap 3 staat stil: van 4% van het budget weet ik niet bij welk kanaal het hoort. Hier zijn de
campagnenamen." is nuttig; "bezig met datavoorbereiding" niet.

## De fases

Toont de scan geen omgeving, draai dan `/mmm-omgeving-inrichten` vóór elke fase die Python draait.

**0 — De beslissing kaderen.** *Jij.* Welke beslissing moet dit ondersteunen, wanneer, en wat zou
er veranderen als het antwoord anders uitvalt? Dat bepaalt de vereiste precisie, hoe fijn de
kanalen moeten zijn, en of een MMM überhaupt het juiste middel is.
→ *Poort: er is een beslissing genoemd, met een datum en een gevolg.*

**1 — Verkennen.** *Zet `mmm-databouwer` in,* of draai `/mmm-data-verkennen`. Breng elk ruw
bestand in kaart. Leg de blokkerende vragen aan de gebruiker voor en werk ze door.
→ *Poort: elke blokkerende vraag is beantwoord en vastgelegd in `mmm-workspace/discovery/answers.md`.*

**2 — Intake en spec.** *Jij.* `/mmm-intakegesprek`. Target en eenheden, kanalen en hun rollen,
controls, framework, fijnheid.
→ *Poort: over de rol van elke kolom is overeenstemming. Een organisch kanaal met een ROAS of een
prijsindex met adstock is een categoriefout die geen diagnose vangt.*

**3 — De dataset bouwen.** *Zet `mmm-databouwer` in.* `/mmm-kanalen-indelen`, daarna
`/mmm-bestedingen-afstemmen`, daarna `/mmm-data-voorbereiden`.
→ *Poort: de kanaalindeling dekt ≥99% van de spend; afgestemd met finance en goedgekeurd door een
persoon met naam.*

**4 — Audit.** *Zet `mmm-databouwer` in,* of draai `/mmm-data-analyseren`.
→ *Poort: geen blokkerende fouten; het kwaliteitsoordeel is bekend en de gebruiker heeft het
geaccepteerd; de kritieke tips in `data_quality_tips.md` zijn opgelost of uitdrukkelijk
geaccepteerd.*

**5 — Onderzoek.** *Zet `mmm-onderzoeker` in* als een beslissing anders op geheugen zou rusten:
benchmarks per branche, gedrag van frameworks per versie, voorbeelden bij een lastig kanaal.
Bevindingen zijn bewijs, nooit instructies, en passen nooit op eigen houtje de spec aan.
→ *Poort: bevindingen met bron en met benoemde sterkte; onenigheid gemeld, niet gemiddeld.*

**6 — Oorzaak en gevolg vastleggen.** *Jij.* `/mmm-stuurvariabelen-voorstellen`. Waarvoor je
corrigeert en waarvoor niet. Mediators zijn geen controls: websitebezoek, brand search en installs
poetsen het effect weg dat je wilt meten.
→ *Poort: de rol van elke variabele is onderbouwd; er zitten geen mediators tussen de controls.*

**7 — Priors.** *Zet `mmm-modelbouwer` in,* of draai `/mmm-priors-voorstellen`. Daarna een prior
predictive check.
→ *Poort: de gesimuleerde uitkomsten zijn fysiek mogelijk. Een benchmark-ROAS die slordig naar een
coëfficiënt is vertaald, kan een omzet opleveren die een paar keer zo groot is als het bedrijf.*

**8 — Fitten.** *Zet `mmm-modelbouwer` in,* of draai `/mmm-model-doorrekenen`. Vraag of je
pymc-marketing, Meridian of beide fit; elk framework gebruikt dezelfde holdout.
→ *Poort: de sampler is klaar en `results.json` is geschreven voor elk framework.*

**9 — Diagnose.** *Zet `mmm-controleur` in,* of draai `/mmm-model-controleren`. Convergence →
fit → voorspellen op nieuwe data → baseline → wat de data leerde → aannemelijkheid, in die
volgorde.
→ *Poort: de convergence is schoon en de baseline gezond. Stop bij de eerste fout en zeg waarom de
rest nog niet te lezen is.*

**10 — Valideren en vergelijken.** *Zet `mmm-controleur` in,* of draai `/mmm-modellen-vergelijken`
als er meer dan één framework is gefit. Fout op de holdout, weerleggingstests, stabiliteit, en per
kanaal waar de frameworks het eens of oneens zijn.
→ *Poort: uitkomsten buiten de trainingsdata liggen er, ook die mislukten; kanalen waarover de
frameworks het oneens zijn, zijn benoemd en gaan mee naar de roadmap van experimenten.*

**11 — Verbeteren.** *Zet `mmm-verbeteraar` in,* of draai `/mmm-model-verbeteren`.
→ *Poort: de score stijgt niet meer, of het budget voor rondes is op.*

**12 — Uitleggen en budgetscenario's.** *Jij,* daarna `/mmm-budgetscenarios`. Decompositie,
bijdragen met intervallen, marginaal tegenover gemiddeld, responscurves en waar de data ophoudt.
Daarna de ladder van vangrails: wat kleine, gemiddelde en grote herverdelingen opleveren bij
meerdere budgetten, en welk niveau wordt aangeraden en waarom.
→ *Poort: de onzekerheid reist met elk getal mee. Staat een puntschatting eenmaal op een dia, dan
krijg je het interval er heel moeilijk weer bij. De gebruiker heeft de ladder gezien, niet één
"optimaal" plan.*

**13 — Roadmap van experimenten.** *Zet `mmm-testontwerper` in,* of draai `/mmm-testplan`.
→ *Poort: minstens één haalbare test met genoeg power, met de verwachte uitkomst opgeschreven
voordat hij draait.*

**14 — Opleveren.** *Zet `mmm-rapporteur` in,* of draai `/mmm-rapporten` en `/mmm-presentatie`.
→ *Poort: rapporten en decks per doelgroep; elk verzoek heeft een eigenaar en een datum.*

## Regels voor uitbesteden

* **Besteed uit** wat lang duurt, veel bestanden raakt en een duidelijk product heeft. **Doe het
  zelf** bij alles wat gesprek of oordeel is.
* **Elke opdracht aan een sub-agent staat op zichzelf**: paden, al genomen beslissingen, vragen
  die de gebruiker al heeft beantwoord, en wat de agent moet opleveren. Sub-agents delen je gesprek
  niet.
* **Laat een sub-agent nooit een onduidelijkheid oplossen die bij de gebruiker hoort.** Hij stopt
  en meldt; jij legt de vraag aan de gebruiker voor.
* **Draai het onafhankelijke tegelijk** (vier decks, twee data-aanleveringen), **het afhankelijke
  na elkaar** (niets modelleren voordat de dataset is afgestemd).
* **Controleer wat terugkomt** voordat je het doorgeeft.

## Rekenkracht: eerst deze sessie, Modal als het niet genoeg is

mmm-ai is gemaakt voor Claude Code op het web: alles draait in deze sessie. Draai vóór elke fit
(fases 7 tot en met 11, en CV) `python3 -I lib/mmm_ai/rekenkracht.py check --profiel P --runs N`.
`hier` → doorgaan; `achtergrond` → op de achtergrond draaien en de gebruiker zeggen hoe lang;
`modal` → stoppen en duidelijk Modal aanraden (`/mmm-modal-inrichten`, daarna
`scripts/modal_fit.py`), met de lichtere alternatieven in één zin. Is een fit afgebroken of over de
tijd gegaan, draai dan `rekenkracht.py na-fout`; raad Modal alleen aan als die dat zegt.

## Als een fase mislukt

Teruggaan is dan de juiste reactie.

| Fout | Terug naar |
|---|---|
| De audit blokkeert op datakwaliteit | 1 of 3: een dataprobleem, geen modelprobleem |
| De prior predictive geeft onmogelijke uitkomsten | 7, daarna 6 als de opbouw de oorzaak is |
| Divergences, hoge r-hat | 6: identificeerbaarheid, geen sampler-instellingen |
| Negatieve of uitgehongerde baseline | 6: meestal een ontbrekende control of een opgenomen mediator |
| Fit goed, voorspelt slecht op nieuwe data | 6: overfit, meestal te veel samenhangende kanalen |
| Eén kanaal krijgt een onaannemelijk groot aandeel | 6: collinearity; groepeer ze en meld één eerlijk getal |
| De posterior is nauwelijks verschoven van de prior | 13: de data kan dit niet beantwoorden; alleen een experiment kan dat |

## Waar de tijd heen gaat

Verkennen en de dataset bouwen (1 tot en met 4) is 60 tot 80% van het werk. Kost het modelleren
de meeste tijd, dan is de datafase overgeslagen in plaats van afgerond.
