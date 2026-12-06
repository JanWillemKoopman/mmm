# Backlog: MMM-omgeving Van den Udenhout

Plan: Claude Code (web), met eigen kopieën van agent-mmm en de PyMC Labs-skills in deze repository, dus zonder plugins. Voorlopig werken we met demodata. Het rekenwerk draait op Modal, de uitkomsten gaan naar Supabase (GEO, tabellen `website_mmm_*`).
Er gaat geen klantdata in deze openbare repository.

Status: `[ ]` open · `[~]` bezig · `[x]` klaar

## Fase 1: basis met PyMC (nu)

- [ ] Modal-token aanmaken en `MODAL_TOKEN_ID` / `MODAL_TOKEN_SECRET` in de omgevingsinstellingen zetten (dit doet de gebruiker zelf)
- [x] Locatie: deze repository (`website`) in plaats van een aparte repository `mmm_ai`, omdat GitHub het aanmaken van een nieuwe repository vanuit de sessie weigerde. Voorlopig alleen demodata, dus de repository mag openbaar blijven.
- [x] Alles kopiëren naar de repository, zonder plugins of externe afhankelijkheden (besluit 2026-12-06):
  - agent-mmm (de gebruiker heeft toestemming): skills, commands, agents, `lib/`, `references/`, tests; de bron-commit en de toestemming vastleggen in `THIRD_PARTY.md`
  - PyMC Labs `pymc-core` en `pymc-marketing` (MIT / Apache-2.0): skills, agents, commands en hooks, met de licentiebestanden erbij
  - alles op een plek zetten waar Claude Code het automatisch laadt (`.claude/skills`, `.claude/commands`, `.claude/agents`)
  - verwijzingen naar `${CLAUDE_PLUGIN_ROOT}` vervangen door paden binnen de repository, en ervoor zorgen dat `references/` gevonden wordt
  - weghalen wat niet nodig is (voor later bewaren: Meridian en Robyn)
- [ ] Testje met `modal run` om te zien of Modal vanuit de cloudsessie werkt
- [x] Versies vastzetten: pymc-marketing 1.5.0, PyMC 6.4.0 en ArviZ 1.3.0 (`requirements-lock.txt`). Alle 578 tests slagen.
- [ ] `modal_fit.py` schrijven (opgezet zoals `mmm_sampler.py` in decision-lab)
- [ ] Supabase-tabellen aanmaken: `website_mmm_stappen`, `_specs`, `_runs`, `_kanaalresultaten`, `_budgetplannen`
- [x] `CLAUDE.md` met spelregels schrijven:
  - stop bij elke stap;
  - reken altijd via Modal;
  - het eindmodel gebruikt alle data, de betrouwbaarheid toetsen we met time-slice cross-validation;
  - noem getallen alleen met bandbreedte
- [x] Proefrun op `data/demo/example_dataset.csv`, lokaal met het snelle profiel (run `2026-12-06T00-23_v01`). Alle drie de werkelijke ROAS-waarden (2,0 / 3,5 / 6,0) vallen binnen het 90%-interval.
- [x] Grote run op alle 104 weken met het definitieve profiel (2000 trekkingen × 4 ketens), lokaal in ongeveer 2 minuten 40 seconden (run `2026-12-06_final_alldata`). Diagnose: PASS, 0 divergenties, R-hat ≤ 1,002, ESS ≥ 2793.
- [x] Time-slice CV in 3 folds van 13 weken (`scripts/cv_time_slice.py`), lokaal in ongeveer 3 minuten. Gemiddelde R² test 0,977, MAPE 1,4%. De ROAS is stabiel over de folds.
- [ ] Bepalen of Modal nog nodig is: bij demodata niet. Wel bij echte data met veel kanalen of geo's, of bij een Meridian-run (fase 2).
- [ ] Bekijken of Windsor.ai de bestedingen van Van den Udenhout (Meta, Google enzovoort) kan aanleveren

## Fase 2: Meridian (Google) als tweede model

Doel: twee Bayesiaanse modellen op dezelfde invoer en dezelfde testperiode, en die met elkaar vergelijken via `/mmm-compare`.
Zijn ze het eens met smalle bandbreedtes, dan is dat getal betrouwbaar. Zijn ze het oneens, dan is dat kanaal een kandidaat voor een test.

- [x] Een aparte omgeving voor Meridian: `.venv-meridian` met TensorFlow 2.21 en JAX 0.12, lokaal (3 GB, niet in git). Modal is nog niet nodig: de fit duurt ongeveer 45 seconden.
- [x] Meridian-versie: 2.2.2 (de nieuwste) werkt met `meridian_runner.py`
- [x] `meridian_runner.py` lokaal gedraaid, met dezelfde spec en dezelfde 13 testweken als PyMC (runs `2026-12-06_meridian_holdout` en `2026-12-06_pymc_holdout`)
  - Fout in agent-mmm gerepareerd: een landelijk Meridian-model heeft standaard geen seizoen (knots=1). Nu krijgt Meridian dezelfde Fourier-termen als PyMC, en wordt `trend.n_knots` doorgegeven
- [ ] PyMC en Meridian tegelijk laten draaien (op Modal, zodra dat er is)
- [x] `/mmm-compare` uitgevoerd (`mmm-workspace/comparison/`): gelijke voorspelfout (1,0% en 1,3%). Eens over paid search en email, oneens over social
- [ ] Vergelijking opslaan in Supabase
- [ ] Meridian overschat media op de demodata: paid search 2,64 [2,13–3,42] tegenover werkelijk 2,0, social 3,91 [3,74–4,10] tegenover 3,5, basisomzet 13% tegenover ongeveer 30%. Volgende stap: de ROI-priors uit de catalogus van agent-mmm doorgeven aan Meridian (`media_prior_type="roi"`); de runner gebruikt nu de standaardpriors van Meridian

Inschatting: ongeveer een halve dag. Weinig risico.

## Fase 3: Robyn (Meta), optioneel

Alleen oppakken als het echt nodig is, bijvoorbeeld omdat een opdrachtgever erom vraagt.
Let op: Robyn rekent anders. Het is niet Bayesiaans, gebruikt geen priors en geeft geen echte bandbreedtes. Vergelijken met PyMC en Meridian kan daarom alleen met de nodige voorzichtigheid.

- [ ] Een Modal-omgeving met R, Robyn (CRAN) en Nevergrad
- [ ] Het R-script draaien dat agent-mmm maakt (`/mmm-build`); agent-mmm draait het zelf niet
- [ ] Een omzetter schrijven van de Robyn-uitkomst naar `results.json` (die ontbreekt in agent-mmm)
- [ ] Robyn toevoegen aan de vergelijking (die ondersteunt nu alleen PyMC en Meridian), of eerst met de hand vergelijken

Inschatting: 1 à 2 dagen. Dit is het meest foutgevoelige deel.

## Doorlopend: begrijpelijke communicatie voor data-analisten

Doelgroep: data-analisten zonder ervaring met MMM of diepgaande statistiekkennis (besluit 2026-12-06).

- [x] Communicatieregels bovenaan `CLAUDE.md`: benoem en leg uit, eerst de conclusie, leg keuzes uit, vertaal intervallen, diagnostiek als oordeel
- [x] Begrippenlijst `docs/begrippen.md`: elke vakterm met wat het is, waarom het ertoe doet en waar je op let
- [x] Doelgroepblok bovenaan alle 11 agents (agent-mmm en PyMC Labs)
- [ ] De rapporten die de Python-code maakt (`audit_report.md`, `diagnostics_report.md`, `prior_audit_report.md`, `cv_report.md`, rapporten voor directie en marketing) uitbreiden met een Nederlandse samenvatting in gewone taal bovenaan; de technische details blijven eronder staan
- [ ] Een commando `/mmm-uitleg <begrip of bestand>` dat een term of rapport in gewone taal uitlegt
- [ ] Na de eerste echte sessies: controleren of de antwoorden begrijpelijk zijn, en de regels en de begrippenlijst aanscherpen op basis van wat onduidelijk bleef

## Template voor anderen (besluit 2026-12-06)

Doel: junior data-analisten kunnen met deze repository een MMM van begin tot eind uitvoeren, stap voor stap, met een leesbaar rapport als eindresultaat. Keuzes: privé delen, alleen Nederlands, Claude Code is vereist, elke gebruiker maakt een eigen Supabase-project.

### Fase 1: delen voorbereiden
- [x] `mmm-workspace/` in `.gitignore`; de demo-uitvoer staat in `examples/demo-uitvoer/`
- [x] README als startgids voor een junior (wat heb je nodig, hoe start je, wat krijg je, privacy, grenzen)
- [ ] Aparte repository met een eigen naam (nu `website`, met testpagina en Vercel); `CLAUDE.md` noemt zich nog `mmm_ai`
- [ ] Schriftelijke bevestiging van de maker van agent-mmm (geen LICENSE in de bron, alleen mondelinge toestemming). Bij privé delen is dit minder dringend, maar leg het vast
- [ ] Eigen LICENSE-bestand voor de eigen onderdelen (keuze nog open)

### Fase 2: rapport volledig uit de resultaten
- [x] `scripts/maak_rapport_nl.py` genereert alle tekst en oordelen uit de uitvoer (rood / oranje / groen, aandachtspunten, budget, experimentplan). Geen demo-specifieke tekst meer; `bekende_roas.json` is optioneel
- [x] Test (`tests/test_rapport_nl.py`) die het rapport uit de demo-uitvoer maakt
- [x] `/mmm-report` roept het script aan
- [ ] Het script opnemen in de Python-bibliotheek (`lib/agent_mmm/reports/`) in plaats van `scripts/`
- [ ] Nederlandse samenvatting bovenaan de Engelse code-rapporten (audit, diagnose, cv)
- [ ] `/mmm-uitleg <begrip of bestand>`

### Fase 3: Supabase-laag
- [x] Tabelontwerp als sjabloon (`supabase/mmm_tabellen.sql.tmpl`, voorvoegsel instelbaar via `scripts/supabase_sql.py`), RLS aan, geen toegang voor anon en ingelogde gebruikers
- [x] Toegepast op GEO met voorvoegsel `website_mmm_` (8 tabellen, migratie `supabase/migrations/20261206_website_mmm_tabellen.sql`)
- [x] Opslaglaag `lib/agent_mmm/store.py` met tests (nepverbinding) en `scripts/supabase_opslaan.py`: data uploaden en ophalen, runs, rapporten, budget en spec opslaan
- [x] Beschrijving voor een junior: `docs/supabase.md`
- [ ] Live getest met echte sleutel tegen GEO (kan niet vanuit de cloudsessie: alleen het project "MMM" is aan de proxy gekoppeld, en dat is een andere app)
- [x] Data in de chat plaatsen: `/mmm-data-uploaden` (onderzoeken, samen schoonmaken, akkoord vragen, opslaan in Supabase, teruglezen, opruimen). Excel wordt gelezen (openpyxl toegevoegd aan de lock). Wat er met de data is gedaan wordt mee opgeslagen (`bewerkingen`)
- [ ] Het commando testen met een echt bestand dat in de chat is geplaatst (waar zo'n bestand in de sessie terechtkomt is nog niet getest)
- [ ] Na elke stap van `/mmm-run` de voortgang in `stappen` opslaan, en een nieuwe sessie laten hervatten vanuit Supabase
- [ ] Rapporten en runs automatisch opslaan na `/mmm-fit` en `/mmm-report`
- [ ] Rijbeveiliging per gebruiker (nu: alleen service role) als meerdere mensen één project delen

### Fase 4: ervaring voor een junior
- [ ] Eén startpunt: alleen `/mmm-run` zichtbaar, de rest als "geavanceerd"; bovenaan elke stap "stap x van 9"
- [ ] **Meerdere losse bestanden in de chat tot één modelbestand samenvoegen.** De gebruiker plaatst los van elkaar bijvoorbeeld een export per advertentieplatform, een financieel overzicht en een bestand met acties of prijzen, in verschillende formaten (CSV, Excel, meerdere bladen), met verschillende datumnotaties, periodes (dag of week) en kolomnamen. Claude moet dat zelf klaarzetten tot één tabel (een rij per week, een kolom per kanaal) die het model kan gebruiken.
  - Wat er al is: `/mmm-discover` bekijkt alle bestanden en doet voorstellen voor de koppeling (`propose_joins`), `/mmm-map-channels` zet campagnes om naar kanalen, `/mmm-reconcile` legt bestedingen naast de boekhouding, `/mmm-prepare-data` vult gaten.
  - Wat ontbreekt: een stap die het samenvoegen echt **uitvoert** (nu bestaat alleen het voorstel), met een duidelijk overzicht van wat er is gekoppeld, wat niet past en wat is weggevallen; omgaan met dagen versus weken en met verschillende valuta's; en een eindcontrole dat er niets dubbel is geteld.
  - Te doen: (1) een functie in `lib/agent_mmm/` die de bestanden samenvoegt volgens de bevestigde regels en een rapport maakt; (2) `/mmm-data-uploaden` uitbreiden voor meerdere bestanden in één gesprek (bestanden verzamelen, samen onderzoeken, één poort voor het koppelplan); (3) een test met een nepmap van 3 tot 4 verschillende bestanden die samen de demodata opleveren; (4) uitproberen met echte bestanden van een junior.
  - Succescriterium: uit 3 verschillende bestanden komt dezelfde tabel als `data/demo/example_dataset.csv`, en het model vindt dezelfde ROAS terug.
- [ ] Sjabloon-CSV en kolomgids; voorcontrole van data in gewone taal (genoeg weken, genoeg kanalen)
- [ ] Controlepoort voor een ervaren collega voordat het rapport "klaar" is (checklist)
- [ ] Twee of drie echte junioren de route laten doorlopen en opschrijven waar ze vastlopen

### Fase 5: gemak en vertrouwen
- [ ] CI (GitHub Actions) voor de tests en de demo-toets (bekende ROAS terugvinden)
- [ ] Codespaces of devcontainer, en één commando voor opzet en demo
- [ ] Meridian en Robyn als "experimenteel" markeren; PyMC is de standaard (Meridian overschat media op de demodata)
