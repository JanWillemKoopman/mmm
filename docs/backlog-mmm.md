# Backlog: MMM-omgeving Van den Udenhout

Plan: Claude Code (web), met de MMM-toolkit en de PyMC Labs-skills in deze repository, dus zonder plugins. Voorlopig werken we met demodata. Het rekenwerk draait op Modal, de uitkomsten gaan naar Supabase (GEO, tabellen `website_mmm_*`).
Er gaat geen klantdata in deze openbare repository.

Status: `[ ]` open · `[~]` bezig · `[x]` klaar

## Fase 1: basis met PyMC (nu)

- [ ] Modal-token aanmaken en `MODAL_TOKEN_ID` / `MODAL_TOKEN_SECRET` in de omgevingsinstellingen zetten (dit doet de gebruiker zelf)
- [x] Locatie: deze repository (`website`) in plaats van een aparte repository `mmm_ai`, omdat GitHub het aanmaken van een nieuwe repository vanuit de sessie weigerde. Voorlopig alleen demodata, dus de repository mag openbaar blijven.
- [x] Alles kopiëren naar de repository, zonder plugins of externe afhankelijkheden (besluit 2026-12-06):
  - de MMM-toolkit: skills, commands, agents, `lib/`, `references/`, tests; licentie vastleggen in `THIRD_PARTY.md`
  - PyMC Labs `pymc-core` en `pymc-marketing` (MIT / Apache-2.0): skills, agents, commands en hooks, met de licentiebestanden erbij
  - alles op een plek zetten waar Claude Code het automatisch laadt (`.claude/skills`, `.claude/commands`, `.claude/agents`)
  - verwijzingen naar `${CLAUDE_PLUGIN_ROOT}` vervangen door paden binnen de repository, en ervoor zorgen dat `references/` gevonden wordt
  - weghalen wat niet nodig is (voor later bewaren: Meridian en Robyn)
- [ ] Testje met `modal run` om te zien of Modal vanuit de cloudsessie werkt (`/mmm-modal-inrichten`, stap 3 en 4; api.modal.com is bereikbaar, een echte run wacht op een account)
- [x] Versies vastzetten: pymc-marketing 1.5.0, PyMC 6.4.0 en ArviZ 1.3.0 (`requirements-lock.txt`). Alle 578 tests slagen.
- [x] `scripts/modal_fit.py` geschreven: dezelfde fit op Modal, met de versies uit de lock. Het rekendeel is lokaal getest; een echte Modal-run nog niet.
- [ ] Supabase-tabellen aanmaken: `website_mmm_stappen`, `_specs`, `_runs`, `_kanaalresultaten`, `_budgetplannen`
- [x] `CLAUDE.md` met spelregels schrijven:
  - stop bij elke stap;
  - reken in de sessie; Modal alleen als de rekenkrachtcheck (`lib/mmm_ai/rekenkracht.py`) dat aanraadt (aangepast 2026-12-06);
  - het eindmodel gebruikt alle data, de betrouwbaarheid toetsen we met time-slice cross-validation;
  - noem getallen alleen met bandbreedte
- [x] Proefrun op `data/demo/example_dataset.csv`, lokaal met het snelle profiel (run `2026-12-06T00-23_v01`). Alle drie de werkelijke ROAS-waarden (2,0 / 3,5 / 6,0) vallen binnen het 90%-interval.
- [x] Grote run op alle 104 weken met het definitieve profiel (2000 trekkingen × 4 ketens), lokaal in ongeveer 2 minuten 40 seconden (run `2026-12-06_final_alldata`). Diagnose: PASS, 0 divergenties, R-hat ≤ 1,002, ESS ≥ 2793.
- [x] Time-slice CV in 3 folds van 13 weken (`scripts/cv_time_slice.py`), lokaal in ongeveer 3 minuten. Gemiddelde R² test 0,977, MAPE 1,4%. De ROAS is stabiel over de folds.
- [x] Bepalen of Modal nog nodig is: alleen als de rekenkrachtcheck vóór een fit "modal" zegt (te weinig tijd, geheugen of schijf in de sessie), bijvoorbeeld bij data per regio of veel fits achter elkaar.
- [ ] Bekijken of Windsor.ai de bestedingen van Van den Udenhout (Meta, Google enzovoort) kan aanleveren

## Fase 2: Meridian (Google) als tweede model

Doel: twee Bayesiaanse modellen op dezelfde invoer en dezelfde testperiode, en die met elkaar vergelijken via `/mmm-modellen-vergelijken`.
Zijn ze het eens met smalle bandbreedtes, dan is dat getal betrouwbaar. Zijn ze het oneens, dan is dat kanaal een kandidaat voor een test.

- [x] Een aparte omgeving voor Meridian: `.venv-meridian` met TensorFlow 2.21 en JAX 0.12, lokaal (3 GB, niet in git). Modal is nog niet nodig: de fit duurt ongeveer 45 seconden.
- [x] Meridian-versie: 2.2.2 (de nieuwste) werkt met `meridian_runner.py`
- [x] `meridian_runner.py` lokaal gedraaid, met dezelfde spec en dezelfde 13 testweken als PyMC (runs `2026-12-06_meridian_holdout` en `2026-12-06_pymc_holdout`)
  - Fout gerepareerd: een landelijk Meridian-model heeft standaard geen seizoen (knots=1). Nu krijgt Meridian dezelfde Fourier-termen als PyMC, en wordt `trend.n_knots` doorgegeven
- [ ] PyMC en Meridian tegelijk laten draaien (op Modal, zodra dat er is)
- [x] `/mmm-modellen-vergelijken` uitgevoerd (`examples/demo-workspace/comparison/`): gelijke voorspelfout (1,0% en 1,3%). Eens over paid search en email, oneens over social
- [ ] Vergelijking opslaan in Supabase
- [ ] Meridian overschat media op de demodata: paid search 2,64 [2,13–3,42] tegenover werkelijk 2,0, social 3,91 [3,74–4,10] tegenover 3,5, basisomzet 13% tegenover ongeveer 30%. Volgende stap: de ROI-priors uit de priorcatalogus (`references/prior_catalog.yaml`) doorgeven aan Meridian (`media_prior_type="roi"`); de runner gebruikt nu de standaardpriors van Meridian

Inschatting: ongeveer een halve dag. Weinig risico.

## Fase 3: Robyn (Meta), optioneel

Alleen oppakken als het echt nodig is, bijvoorbeeld omdat een opdrachtgever erom vraagt.
Let op: Robyn rekent anders. Het is niet Bayesiaans, gebruikt geen priors en geeft geen echte bandbreedtes. Vergelijken met PyMC en Meridian kan daarom alleen met de nodige voorzichtigheid.

- [ ] Een Modal-omgeving met R, Robyn (CRAN) en Nevergrad
- [ ] Het R-script draaien dat `/mmm-model-bouwen` maakt; de toolkit draait het zelf niet
- [ ] Een omzetter schrijven van de Robyn-uitkomst naar `results.json` (die ontbreekt nog)
- [ ] Robyn toevoegen aan de vergelijking (die ondersteunt nu alleen PyMC en Meridian), of eerst met de hand vergelijken

Inschatting: 1 à 2 dagen. Dit is het meest foutgevoelige deel.

## Doorlopend: begrijpelijke communicatie voor data-analisten

Doelgroep: data-analisten zonder ervaring met MMM of diepgaande statistiekkennis (besluit 2026-12-06).

- [x] Communicatieregels bovenaan `CLAUDE.md`: benoem en leg uit, eerst de conclusie, leg keuzes uit, vertaal intervallen, diagnostiek als oordeel
- [x] Begrippenlijst `docs/begrippen.md`: elke vakterm met wat het is, waarom het ertoe doet en waar je op let
- [x] Doelgroepblok bovenaan alle 11 agents
- [ ] De rapporten die de Python-code maakt (`audit_report.md`, `diagnostics_report.md`, `prior_audit_report.md`, `cv_report.md`, rapporten voor directie en marketing) uitbreiden met een Nederlandse samenvatting in gewone taal bovenaan; de technische details blijven eronder staan
- [ ] Een commando `/mmm-uitleg <begrip of bestand>` dat een term of rapport in gewone taal uitlegt
- [ ] Na de eerste echte sessies: controleren of de antwoorden begrijpelijk zijn, en de regels en de begrippenlijst aanscherpen op basis van wat onduidelijk bleef
