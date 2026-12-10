# mmm-ai

Een werkomgeving voor Bayesiaanse media mix modeling in Claude Code op het web. Claude bouwt, schat en
valideert het model en licht elke methodologische keuze toe.

## Wat is mmm-ai?

mmm-ai is een kant-en-klare werkomgeving voor media mix modeling (MMM). Het rekenwerk draait op
[PyMC](https://www.pymc.io/) en [pymc-marketing](https://www.pymc-marketing.io/), open-source
bibliotheken voor probabilistisch programmeren en Bayesiaanse marketinganalyse in Python.

Het onderliggende model is een **Bayesiaans regressiemodel**. Het verklaart je KPI per week uit de
mediabestedingen per kanaal, aangevuld met controlevariabelen zoals seizoen, prijs en feestdagen.
Anders dan een klassieke regressie levert het geen losse puntschattingen op, maar een volledige
kansverdeling (de posterior) voor elke parameter. Elke uitkomst krijgt zo een geloofwaardigheidsinterval
(credible interval) mee, waardoor de onzekerheid expliciet zichtbaar blijft.

**Hoe begin je?** Kopieer deze repository naar je eigen GitHub, open hem in
[Claude Code op het web](https://claude.ai/code) en typ `/mmm-starten`. De stappen staan hieronder
bij [Zo begin je](#zo-begin-je).

## Waarom media mix modeling, en waarom nu?

Cookiewetgeving en strengere privacyregels tasten de meetbaarheid van online marketing aan. Bezoekers
weigeren cookies via toestemmingsbanners en browsers blokkeren steeds meer tracking. Attributie op
klik- of bezoekersniveau, zoals last-click of multi-touch attributie, wordt daardoor onvollediger en
minder betrouwbaar.

Media mix modeling heeft die gegevens niet nodig. Het werkt met geaggregeerde tijdreeksen, namelijk de
bestedingen per kanaal en de KPI per week, zonder cookies of persoonsgegevens. Daarmee schat je op
hoofdlijnen welk deel van je KPI (bijvoorbeeld sales of leads) aan elk kanaal toe te schrijven is, en
hoe je het mediabudget doelmatiger verdeelt.

Dat verklaart de hernieuwde belangstelling voor de methode. Google (Meridian) en Meta (Robyn) hebben er
inmiddels eigen open-source frameworks voor uitgebracht.

## Wat is media mix modeling?

De kernvraag is welk deel van je resultaat **incrementeel** is, dus zonder de inzet van een kanaal niet
was gerealiseerd.

**Wat levert een media mix model op?**

- Per kanaal de ROAS (opbrengst per uitgegeven euro) of de CPA (kosten per lead of verkoop), met een
  interval.
- De baseline, het deel van je resultaat dat ook zonder marketing was ontstaan.
- Responscurves en het marginale rendement, zodat je ziet waar extra budget nog loont en waar
  verzadiging optreedt.
- Budgetscenario's die hetzelfde budget in kleine en grotere stappen herverdelen, inclusief de
  onzekerheid.
- Een roadmap van incrementaliteitstests voor kanalen waarover het model onzeker blijft.
- Rapporten en presentaties per doelgroep, zoals CMO, CFO en marketingteam.

**Hoe werkt het?** Het model benut de variatie in bestedingen over de tijd. Het zet weken met hoge en
lage mediadruk tegen elkaar af en corrigeert daarbij voor controlevariabelen. Twee transformaties
maken de relatie tussen besteding en resultaat realistisch.

- **Adstock** (carry-over). Het effect van reclame ijlt een aantal weken na. Standaard gebruikt mmm-ai
  een geometrisch vervalpatroon.
- **Saturation** (verzadiging). Elke extra euro levert minder op dan de vorige, het principe van
  afnemende meeropbrengst. Standaard modelleert mmm-ai dat met een logistische curve.

**Beperkingen.** Een MMM is een observationeel model. Het meet samenhang in historische data, en de
causale interpretatie rust op aannames, zoals de keuze van de juiste controlevariabelen. Een breed
interval betekent dat de data een kanaal niet scherp kunnen onderscheiden, bijvoorbeeld door
multicollineariteit (kanalen die steeds tegelijk aan- en uitgaan). Een incrementaliteitstest, zoals
een geo-lift test waarbij je een kanaal tijdelijk uitzet in een deel van de regio's, levert dan
sterker bewijs. De uitkomst van zo'n test kun je als kalibratie in het model opnemen.

## Wat heb je nodig?

- Een Claude-abonnement met toegang tot Claude Code op het web.
- Een GitHub-account.
- Data op weekniveau, als CSV of Excel. Minimaal de bestedingen per kanaal en de KPI (sales, leads of
  omzet). Twee jaar (104 weken) of meer is wenselijk en één jaar (52 weken) is de ondergrens. Met één
  jaar kan het model het seizoenspatroon schatten, met twee jaar kun je het ook valideren.
  Controlevariabelen zoals prijs of acties maken het model sterker.

Een eigen Python-installatie of server is niet nodig. Claude installeert en draait alles in de sessie.

## Zo begin je

1. **Kopieer de repository.** Kies op GitHub **Use this template** en maak een privé-repository aan.
   Een fork kan ook.
2. **Open Claude Code.** Ga naar [claude.ai/code](https://claude.ai/code), koppel je GitHub-account
   en start een sessie met je kopie.
3. **Typ `/mmm-starten`.** Bij de eerste start doorloopt Claude een korte setup. Claude installeert de
   rekenomgeving op vaste versies (een paar minuten) en vraagt of je Supabase wilt gebruiken
   (optioneel). Daarna begint het project.
4. **Begin met de demodata.** Kies na de setup voor de proefrit. De demodata zijn een synthetische
   dataset van 104 weken met een bekende ground truth. De werkelijke ROAS is 2,0 voor paid search, 3,5
   voor social en 6,0 voor e-mail. Zo controleer je of het model die waarden binnen de intervallen
   terugvindt, voordat je met eigen data werkt.

**Tip.** Laat Claude de installatie opslaan als setupscript van je cloudomgeving. Nieuwe sessies zijn
dan direct bruikbaar, zonder opnieuw te installeren.

## De 15 stappen

Een project doorloopt 15 stappen (0 tot en met 14). Bovenaan elk bericht laat Claude zien in welke stap
je zit.

| Stap | Wat gebeurt er? | Wat doe jij? |
|---|---|---|
| 0. Het doel bepalen | De beslissing vastleggen die het model moet onderbouwen, met termijn en gevolg. | De beslissing en de deadline aanleveren. |
| 1. Je data bekijken | De exports profileren, zoals datumformaat, granulariteit, valuta en de rol van elke kolom. | Open vragen over de data beantwoorden. |
| 2. Afspreken wat we meten | De specificatie opstellen, met de KPI, de kanalen en hun rol en het framework. | De specificatie goedkeuren. |
| 3. De tabel maken | Campagnes aan kanalen koppelen, bestedingen afstemmen met finance en één weektabel bouwen, met een logboek van elke bewerking. | Beslissen over ontbrekende waarden en afwijkingen. |
| 4. De data controleren | Een data-audit op onder meer ontbrekende waarden, trendbreuken, vlakke kanalen, multicollineariteit en het aantal waarnemingen per parameter. | Het kwaliteitsoordeel accepteren of eerst laten repareren. |
| 5. Kennis van buiten zoeken | Benchmarks en methodologische literatuur opzoeken, met bronvermelding. Deze stap is optioneel. | Bepalen of dit nodig is. |
| 6. Andere invloeden kiezen | Controlevariabelen kiezen op basis van een causaal schema, zonder mediators zoals branded search of websitebezoek. | De lijst goedkeuren. |
| 7. Verwachtingen vooraf vastleggen | Priors per kanaal opstellen en toetsen met een prior predictive check. | Goedkeuren of eigen domeinkennis toevoegen. |
| 8. Het model laten rekenen | De posterior schatten met MCMC-sampling. | Wachten. |
| 9. Het rekenwerk controleren | Convergentiediagnostiek (R-hat, effective sample size, divergenties) en een posterior predictive check. | Niets, tenzij er iets misgaat. |
| 10. De voorspelling testen | Out-of-sample validatie met een holdout en time-slice cross-validation. | De uitkomst beoordelen. |
| 11. Het model verbeteren | Een toernooi van modelvarianten, waarna de priors met de posterior worden aangescherpt. | De gekozen variant goedkeuren. |
| 12. Resultaten en budget | Bijdragen, ROAS en responscurves, plus budgetscenario's van ±10% tot tussen 0 en 2 keer de huidige besteding. | Kiezen hoe ver de herverdeling mag gaan. |
| 13. Een proef plannen | Een incrementaliteitstest ontwerpen, met poweranalyse en een vooraf vastgelegde verwachting. | Kiezen of en welke test. |
| 14. Rapport en presentatie | Rapporten en presentaties per doelgroep. | Het rapport goedkeuren. |

**Poorten.** Na elke stap volgt een poort, een beslismoment waarop Claude de tussenresultaten toelicht
en pas na jouw akkoord verdergaat. Elke poort heeft een expliciet criterium. Zo wordt er geen model
geschat op een dataset die niet is gecontroleerd, en worden keuzes die domeinkennis vragen nooit
stilzwijgend gemaakt.

De voortgang wordt per project vastgelegd, zodat je later verder kunt. Verandert de invoer van een
afgeronde stap, dan markeert Claude die stap als verouderd. Werk je in een nieuwe cloudsessie, lees dan
ook [Je modellen bewaren](#je-modellen-bewaren-optioneel).

## Hoe Claude werkt met commando's, skills en agents

De werkverdeling lijkt op die van een adviesteam. Jij bent de opdrachtgever. Claude is de projectleider
die het gesprek voert, het werk verdeelt en de poorten bewaakt. Daarbij gebruikt Claude drie soorten
bouwstenen.

**Commando's** zijn de opdrachten die je typt. `/mmm-starten` roept de overige stappen zelf aan, dus
je hoeft ze niet te kennen. De belangrijkste zijn deze.

- `/mmm-starten` is het centrale startpunt. Je begint een nieuw model of gaat verder waar je was.
- `/mmm-setup` richt de omgeving in. Claude start dit zelf als het nodig is.
- `/mmm-voortgang` toont de status van elke stap, zonder iets te wijzigen.
- `/mmm-rapporten` maakt rapporten per doelgroep, met grafieken en een interactief HTML-rapport.
- `/mmm-presentatie` maakt een presentatie, met sprekersnotities en te verwachten bezwaren.

De overige commando's staan in `.claude/commands/`.

**Skills** zijn naslagmodules die Claude per onderwerp raadpleegt. Ze behandelen onder meer
datakwaliteit, modelspecificatie, causale identificatie, diagnostiek, validatie, budgetoptimalisatie,
experimenten en rapportage, en bevatten naslag over Google Meridian en Meta Robyn. Daarnaast zijn de
PyMC-skills van PyMC Labs, de ontwikkelaars van pymc-marketing, opgenomen. De skills staan in
`.claude/skills/`.

**Agents** zijn specialisten aan wie de projectleider afgebakende taken uitbesteedt. Ze staan in
`.claude/agents/`.

| Agent | Taak |
|---|---|
| `mmm-projectleider` | Coördineert het project en bewaakt de poorten. In het hoofdgesprek vervult Claude deze rol zelf. |
| `mmm-databouwer` | Profileert ruwe exports, koppelt campagnes aan kanalen en bouwt de modeldataset. |
| `mmm-modelbouwer` | Vertaalt de specificatie naar een model, stelt de priors op en voert de fit uit. |
| `mmm-controleur` | Beoordeelt convergentie, fit, out-of-sample prestaties en de plausibiliteit van de attributie. |
| `mmm-verbeteraar` | Draait het toernooi van modelvarianten en scherpt de priors aan met de posterior. |
| `mmm-testontwerper` | Ontwerpt incrementaliteitstests, inclusief poweranalyse. |
| `mmm-rapporteur` | Schrijft rapporten en presentaties per doelgroep. |
| `mmm-onderzoeker` | Zoekt benchmarks en methodologische literatuur, met bronvermelding. |
| `mmm-beoordelaar`, `pymc-codebeoordelaar`, `pymc-rekencontroleur` | Onafhankelijke reviewers die alleen lezen. Ze beoordelen de MMM-pijplijn, de PyMC-code en de diagnostiek. |

## Methodologie

Dit deel geeft meer achtergrond. Je hebt het niet nodig om te beginnen.

**Bayesiaanse inferentie.** Je begint met priors, kansverdelingen die vastleggen wat vooraf plausibel
is. Bijvoorbeeld dat een mediaeffect niet negatief is en binnen enkele weken uitdooft. De likelihood
verbindt het model met de data, en samen leveren ze de posterior, waaruit alle uitkomsten volgen.
Priors zijn vooral waardevol bij marketingdata, die meestal kort en ruisig zijn en kanalen bevatten
die sterk samenhangen. mmm-ai controleert ook of de posterior merkbaar afwijkt van de prior (posterior
contraction). Is dat niet zo, dan bevat de data weinig informatie over die parameter.

**Schatting.** pymc-marketing schat het model met MCMC-sampling (Markov chain Monte Carlo). Het
definitieve profiel draait 4 ketens van elk 2.000 trekkingen, met een vaste random seed zodat een run
reproduceerbaar is.

**Diagnostiek.** Een resultaat telt pas als het rekenwerk betrouwbaar is. De normen zijn nul
divergenties, een R-hat van hoogstens 1,01 en een effective sample size (ESS) van minstens 400 per
parameter.

**Validatie.** Het eindmodel wordt op alle data geschat. De voorspelkracht toets je met time-slice
cross-validation (rolling origin). Het model wordt dan telkens op een langere historie getraind en
voorspelt de weken daarna. Stabiele ROAS-schattingen over de folds en een klein verschil tussen
trainings- en testfout wijzen op een robuust model. Een nieuwe opzet moet bovendien op de demodata de
bekende ROAS-waarden binnen de intervallen terugvinden.

**Frameworks.** Standaard werkt mmm-ai met pymc-marketing. Ter vergelijking kun je hetzelfde model ook
met Google Meridian schatten, op dezelfde trainingsperiode en holdout.

**Vaste versies en tests.** De software staat vast op geteste versies, waaronder pymc-marketing 1.5.0,
PyMC 6.4.0 en ArviZ 1.3.0 (zie `requirements-lock.txt`). Er zijn meer dan 600 geautomatiseerde tests,
en de snelle tests draaien bij elke push via GitHub Actions.

Alle begrippen worden toegelicht in [`docs/begrippen.md`](docs/begrippen.md).

## Rekenkracht

Vóór elke fit schat Claude in of de sessie genoeg rekentijd, geheugen en schijfruimte heeft. Voor de
meeste modellen is dat zo. Langere runs draaien op de achtergrond, met vooraf een schatting van de
duur.

Alleen bij zware modellen, zoals een hiërarchisch model met data per regio of veel varianten
tegelijk, adviseert Claude [Modal](https://modal.com/). Dat is rekenkracht in de cloud die per minuut
wordt afgerekend. Claude start nooit een Modal-run zonder jouw akkoord en noemt altijd lichtere
alternatieven, zoals een kleiner samplingprofiel of minder varianten. Inrichten gaat met
`/mmm-modal-inrichten`.

## Je modellen bewaren (optioneel)

Elk project staat lokaal in `mmm-projecten/<klant>/`, buiten versiebeheer. Een sessie van Claude Code
op het web draait in een tijdelijke cloudomgeving. Wordt die opgeruimd, dan verdwijnen ook de lokale
projecten.

Wil je projecten bewaren of met collega's delen, koppel dan een eigen
[Supabase](https://supabase.com/)-project (een PostgreSQL-database in de cloud). Dat is optioneel en
wordt ingericht tijdens de setup.

- De koppeling loopt via de Supabase-connector van Claude. API-sleutels plak je nooit in de chat.
- Alleen een samenvatting gaat naar Supabase, met de stappen, de specificatie en per run de
  diagnostiek en de uitkomsten per kanaal. Ruwe data en het modelbestand blijven lokaal.
- In een nieuwe sessie zet Claude het project terug uit Supabase. De data lever je dan opnieuw aan.
- Alle tabellen en functies hebben het voorvoegsel `mmm_`. Een apart, leeg project heeft de voorkeur.

## Wat staat waar

| Map of bestand | Inhoud |
|---|---|
| `.claude/` | Commando's, skills en agents voor Claude, plus hooks, zoals bewakers die waarschuwen voor onjuiste PyMC-code. |
| `lib/mmm_ai/` | De Python-code voor data, model, diagnostiek, budgetoptimalisatie en rapportage. |
| `data/demo/` | De synthetische demodata, 104 weken met een bekende ground truth. |
| `examples/demo-workspace/` | Een voorbeeld van alle uitvoer van een volledige run op de demodata. |
| `docs/` | Het stappenplan en de begrippenlijst. |
| `references/` | Catalogi met priors en controlevariabelen, plus onderzoeksbronnen. |
| `tests/` | De geautomatiseerde tests. |
| `CLAUDE.md` | De werkafspraken voor Claude. |

## Spelregels, privacy en licenties

- Zet nooit echte klantdata in git. Daarom negeert git de mappen `mmm-projecten/` en `data/` (behalve
  de demodata).
- Zet nooit wachtwoorden, tokens of API-sleutels in de repository of in de chat.
- mmm-ai valt onder de MIT-licentie (zie `LICENSE`).
- Een deel is overgenomen uit andere open-sourceprojecten. De PyMC-skills, de reviewers, de PyMC-hooks
  en de demodata komen van PyMC Labs. Andere onderdelen zijn afgeleid van een open-sourceproject met een
  MIT-licentie. Alle bronnen en licenties staan in [`THIRD_PARTY.md`](THIRD_PARTY.md).
