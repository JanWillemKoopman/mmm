# mmm-ai

Maak zelf een media mix model met Claude Code in je browser. Claude doet het rekenwerk en legt elke
stap uit in gewone taal.

## Wat is mmm-ai?

mmm-ai is een kant-en-klare werkplaats voor media mix modeling (MMM). Het rekenwerk gebeurt met
[PyMC](https://www.pymc.io/) en [pymc-marketing](https://www.pymc-marketing.io/). Dat is gratis
open-source software voor statistiek.

Het model is een **Bayesiaans regressiemodel**. Een regressiemodel rekent uit hoe sterk je resultaat
samenhangt met dingen die je meet, zoals je uitgaven per kanaal. Bayesiaans betekent dat je niet één
getal krijgt, maar een marge van waarschijnlijke uitkomsten. Zo zie je ook hoe zeker de uitkomst is.

**Voor wie?** Voor data-analisten die goed zijn met data, SQL en dashboards. Je hoeft niet te
programmeren en je hoeft geen statistiek te kennen.

**Hoe begin je?** Kopieer deze repository naar je eigen GitHub, open hem in
[Claude Code op het web](https://claude.ai/code) en typ `/mmm-starten`. De stappen staan hieronder
bij [Zo begin je](#zo-begin-je).

## Waarom media mix modeling, en waarom nu?

Door de cookiewetgeving en privacyregels kun je op je website minder goed meten. Bezoekers weigeren
cookies en browsers blokkeren tracking. Meten per klik of per bezoeker wordt daardoor steeds
minder betrouwbaar.

Een media mix model heeft geen cookies en geen gegevens per persoon nodig. Het werkt met totalen per
week. Hoeveel gaf je per kanaal uit, en hoeveel sales of leads kreeg je? Daarmee zie je op hoofdlijnen
welk deel van je KPI (je belangrijkste resultaat, zoals sales of leads) door elk kanaal komt. En je
ziet hoe je je mediabudget beter verdeelt.

Daarom is media mix modeling weer populair. Google (Meridian) en Meta (Robyn) hebben er zelfs eigen
open-source software voor gemaakt.

## Wat is media mix modeling?

De vraag is simpel. Welk deel van mijn resultaat komt door elk marketingkanaal?

**Wat levert een media mix model je op?**

- Wat elk kanaal oplevert per uitgegeven euro, met een marge.
- Welk deel van je resultaat er ook zonder marketing was geweest.
- Bij welke kanalen extra budget nog weinig doet.
- Een voorstel om hetzelfde budget beter te verdelen, in kleine en in grotere stappen.
- Een plan voor een proef die het model sterker maakt.
- Een rapport en een presentatie voor je team of de directie.

**Hoe werkt het?** Het model legt weken met veel reclame naast weken met weinig reclame. Het houdt
ook rekening met andere invloeden, zoals het seizoen, je prijs en feestdagen. Twee begrippen kom je
vaak tegen.

- **Naijleffect** (adstock). Reclame werkt nog een paar weken door.
- **Verzadiging** (saturation). Elke extra euro levert minder op dan de vorige.

**Wat het niet is.** Een media mix model is geen exacte meting. Het geeft een schatting met een
marge. Een brede marge betekent dat de uitkomst nog onzeker is. Een echte proef, zoals een kanaal een
tijdje uitzetten in één regio, geeft dan meer zekerheid.

## Wat heb je nodig?

- Een Claude-abonnement met toegang tot Claude Code op het web.
- Een GitHub-account.
- Je data. Het liefst twee jaar aan weekcijfers, en minimaal één jaar. Per week je uitgaven per
  kanaal en je resultaat (sales, leads of omzet). Een CSV- of Excel-bestand is prima.

Je hebt geen Python, geen kennis van statistiek en geen eigen server nodig.

## Zo begin je

1. **Kopieer de repository.** Klik op GitHub op **Use this template** en kies een privé-repository.
   Een fork kan ook.
2. **Open Claude Code.** Ga naar [claude.ai/code](https://claude.ai/code), koppel je GitHub-account
   en start een nieuwe sessie met jouw kopie.
3. **Typ `/mmm-starten`.** De eerste keer begint Claude met een korte setup. Die installeert de
   rekensoftware (een paar minuten) en vraagt of je Supabase wilt gebruiken (niet nodig). Daarna
   stelt Claude je vragen.
4. **Begin met de demodata.** Kies na de setup voor de proefrit. De demodata zijn 104 weken verzonnen
   cijfers met een bekend antwoord. De opbrengst per uitgegeven euro is 2,0 voor paid search, 3,5
   voor social en 6,0 voor e-mail. Zo zie je dat het model het goede antwoord terugvindt, voordat je
   je eigen data gebruikt.

**Tip.** Laat Claude de installatie bewaren als het daarom vraagt. Claude zet die dan in het
setupscript van je omgeving (de instellingen van je cloudsessie). Elke nieuwe sessie is dan meteen
klaar en hoeft niet opnieuw te installeren.

## De 15 stappen

Een model maak je in 15 stappen, van 0 tot en met 14. Bovenaan elk bericht laat Claude zien in welke
stap je bent.

| Stap | Wat gebeurt er? | Wat doe jij? |
|---|---|---|
| 0. Het doel bepalen | We leggen vast welke beslissing het model moet helpen nemen. | Je noemt de beslissing en wanneer die valt. |
| 1. Je data bekijken | Claude kijkt welke bestanden er zijn en wat erin staat. | Je beantwoordt vragen over de data. |
| 2. Afspreken wat we meten | We kiezen wat we verklaren (bijvoorbeeld leads) en welke kanalen meedoen. | Je keurt de lijst goed. |
| 3. De tabel maken | Claude voegt alles samen tot één tabel met één rij per week. | Je beslist over ontbrekende of rare waarden. |
| 4. De data controleren | Claude controleert of de data goed genoeg is voor een model. | Je keurt de kwaliteit goed, of laat eerst iets repareren. |
| 5. Kennis van buiten zoeken | Claude zoekt op wat bekend is bij vergelijkbare bedrijven. Deze stap is niet verplicht. | Je zegt of dit nodig is. |
| 6. Andere invloeden kiezen | We bepalen wat naast marketing meetelt, zoals seizoen, prijs of concurrentie. | Je keurt de lijst goed. |
| 7. Verwachtingen vooraf vastleggen | We leggen per kanaal vast wat we vooraf redelijk vinden. | Je keurt het goed, of voegt je eigen kennis toe. |
| 8. Het model laten rekenen | De computer zoekt de verklaring die het best bij de data past. | Niets, alleen wachten. |
| 9. Het rekenwerk controleren | Claude controleert of het rekenwerk goed is gegaan. | Niets, tenzij er iets mis is. |
| 10. De voorspelling testen | Claude kijkt of het model weken voorspelt die het niet kende. | Je keurt de uitkomst goed. |
| 11. Het model verbeteren | Claude probeert een paar varianten en kiest de beste. | Je keurt de keuze goed. |
| 12. Resultaten en budget | Wat levert elk kanaal op, en wat gebeurt er als je budget verschuift? | Je kiest hoe groot de verschuiving mag zijn. |
| 13. Een proef plannen | Claude bedenkt een proef die het model sterker maakt. | Je kiest of je een proef doet, en welke. |
| 14. Rapport en presentatie | Claude maakt de resultaten klaar voor je team en de directie. | Je keurt het rapport goed. |

**Wat is een poort?** Na elke stap stopt Claude. Claude legt uit wat er is gebeurd en gaat pas verder
als jij akkoord geeft. Dat moment heet een poort. Zo neemt Claude nooit een beslissing die bij jou
hoort.

Je kunt altijd stoppen en later verdergaan. Claude houdt bij waar je was. Begin je een nieuwe
cloudsessie, lees dan ook [Je modellen bewaren](#je-modellen-bewaren-optioneel).

## Hoe Claude werkt met commando's, skills en agents

Zie mmm-ai als een klein adviesteam. Jij bent de opdrachtgever. Claude is de projectleider die met je
praat. Het team werkt met drie soorten hulpmiddelen.

**Commando's** zijn de opdrachten die je typt. Je hoeft ze niet uit je hoofd te kennen, want
`/mmm-starten` roept de andere stappen zelf aan. Dit zijn de belangrijkste.

- `/mmm-starten` is de hoofdknop. Je begint een nieuw model of gaat verder waar je was.
- `/mmm-setup` doet de eerste installatie. Claude start dit zelf als het nodig is.
- `/mmm-voortgang` laat zien waar je project staat. Er verandert niets.
- `/mmm-rapporten` maakt rapporten per doelgroep, met grafieken.
- `/mmm-presentatie` maakt een presentatie voor je team of de directie.

De andere commando's staan in `.claude/commands/`.

**Skills** zijn het naslagwerk. Zie ze als handboeken op de plank, één per onderwerp. Claude pakt
erbij wat nodig is. Er zijn handboeken over data, het model, controleren, budget, proeven en
rapporten. Daarnaast is er kennis over PyMC van PyMC Labs, de makers van pymc-marketing. De skills
staan in `.claude/skills/`.

**Agents** zijn de specialisten die de projectleider inschakelt. Ze staan in `.claude/agents/`.

| Agent | Wat doet de agent? |
|---|---|
| `mmm-projectleider` | Stuurt het geheel en bewaakt de poorten. In je gesprek speelt Claude zelf deze rol. |
| `mmm-databouwer` | Maakt van losse bestanden één nette tabel. |
| `mmm-modelbouwer` | Bouwt het model en laat het rekenen. |
| `mmm-controleur` | Keurt of het rekenwerk goed ging en of je de uitkomsten kunt vertrouwen. |
| `mmm-verbeteraar` | Probeert varianten van het model en kiest de beste. |
| `mmm-testontwerper` | Bedenkt proeven die het model sterker maken. |
| `mmm-rapporteur` | Schrijft rapporten en presentaties. |
| `mmm-onderzoeker` | Zoekt kennis van buiten, zoals cijfers uit je branche. |
| `mmm-beoordelaar`, `pymc-codebeoordelaar`, `pymc-rekencontroleur` | Drie reviewers die alleen meelezen en niets veranderen. |

## Onder de motorkap

Dit stuk is voor wie meer wil weten. Je hebt het niet nodig om te beginnen.

**PyMC en pymc-marketing.** PyMC is open-source software voor Bayesiaanse statistiek in Python.
pymc-marketing bouwt daarop voort. Het heeft kant-en-klare onderdelen voor marketing, zoals het
naijleffect en de verzadiging. mmm-ai gebruikt die onderdelen en voegt het stappenplan en de uitleg
toe.

**Wat Bayesiaans betekent.** Je begint met een verwachting vooraf (een prior). Bijvoorbeeld dat het
effect van een kanaal niet negatief is en binnen een paar weken uitdooft. De data stelt die
verwachting bij. Wat je terugkrijgt is een marge van waarschijnlijke waarden. Hoe smaller de marge,
hoe zekerder de uitkomst.

**Hoe we toetsen of het model klopt.** We laten het model weken voorspellen die het niet kende
(time-slice cross-validation). Een model dat alleen het verleden goed beschrijft, valt hier door de
mand. Op de demodata moet het model ook de bekende opbrengst per kanaal terugvinden.

**Vaste versies en tests.** De software staat vast op bekende versies, zoals pymc-marketing 1.5.0 en
PyMC 6.4.0 (zie `requirements-lock.txt`). Zo werkt alles steeds op dezelfde manier. Er zijn meer dan
600 automatische tests. Bij elke wijziging op GitHub draaien de snelle tests vanzelf.

Alle begrippen in gewone taal vind je in [`docs/begrippen.md`](docs/begrippen.md).

## Rekenkracht

De meeste modellen rekenen gewoon in je sessie van Claude Code. Vóór elke berekening controleert
Claude of de sessie dat aankan. Duurt het langer, dan rekent Claude op de achtergrond en zegt het
vooraf hoe lang het duurt.

Alleen bij heel complexe modellen raadt Claude [Modal](https://modal.com/) aan. Denk aan data per
regio, of heel veel varianten tegelijk. Modal is rekenkracht in de cloud die je per minuut betaalt.
Claude vraagt altijd eerst je akkoord en noemt ook lichtere alternatieven. Kies je voor Modal, dan
helpt `/mmm-modal-inrichten` je op weg.

## Je modellen bewaren (optioneel)

Elk model staat in een eigen map per klant, in `mmm-projecten/`. Die map gaat nooit mee naar GitHub.

Let op. Een sessie van Claude Code op het web draait op een computer in de cloud. Die computer wordt na
een tijd opgeruimd, en je modellen zijn dan weg.

Wil je je modellen bewaren of delen met collega's? Koppel dan je eigen
[Supabase](https://supabase.com/)-project (een online database). Dat is niet verplicht. Claude helpt
je ermee tijdens de setup.

- Je koppelt Supabase als connector (een vaste koppeling met een andere dienst) in Claude. Je plakt
  nooit sleutels in de chat.
- Er gaat alleen een samenvatting naar Supabase. Dat zijn de stappen, de afspraken en de uitkomsten
  per kanaal. De ruwe data en het modelbestand gaan er nooit heen.
- In een nieuwe sessie haalt Claude de samenvatting terug. Je data lever je dan opnieuw aan.
- Alle tabellen beginnen met `mmm_`. Gebruik bij voorkeur een apart, leeg project.

## Wat staat waar

| Map of bestand | Wat staat erin? |
|---|---|
| `.claude/` | De commando's, skills en agents voor Claude, plus bewakers die waarschuwen voor fouten in de code. |
| `lib/mmm_ai/` | De Python-code die het werk doet, van data en model tot budget en rapporten. |
| `data/demo/` | De demodata, 104 weken verzonnen cijfers met een bekend antwoord. |
| `examples/demo-workspace/` | Een voorbeeld van alle uitvoer op de demodata. |
| `docs/` | Het stappenplan en de begrippenlijst. |
| `references/` | Lijsten met verwachtingen vooraf per kanaal, andere invloeden en onderzoeksbronnen. |
| `tests/` | De automatische tests. |
| `CLAUDE.md` | De spelregels voor Claude. |

## Spelregels, privacy en licenties

- Zet nooit echte klantdata in git. De mappen `mmm-projecten/` en `data/` (behalve de demodata) worden
  daarom door git genegeerd.
- Zet nooit wachtwoorden of sleutels in de repository of in de chat.
- mmm-ai valt onder de MIT-licentie (zie `LICENSE`).
- Een deel komt uit andere open-sourceprojecten. De skills, agents en bewakers voor PyMC en de demodata
  komen van PyMC Labs. Andere onderdelen zijn afgeleid van een open-sourceproject met een
  MIT-licentie. Alle bronnen en licenties staan in [`THIRD_PARTY.md`](THIRD_PARTY.md).
