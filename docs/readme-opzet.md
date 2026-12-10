# Opzet voor de README van mmm-ai

Werkdocument. Dit is de inhoudsopgave voor de nieuwe `README.md`. In een volgende sessie schrijven we
op basis hiervan de README zelf. Daarna mag dit bestand weg.

## Uitgangspunten

- **Doelgroep:** mensen die de maker niet kent. Ze zijn data-analist en goed met data, SQL en
  dashboards, maar hebben geen ervaring met data science, regressiemodellen of PyMC.
- **Doel:** de lezer kopieert de repository naar een eigen GitHub-account, opent hem in Claude Code op
  het web (claude.ai/code) en kan meteen aan de slag.
- **Taal:** Nederlands, simpel en kort (B1). Vaktermen alleen als het moet, met uitleg tussen haakjes.
  De toon volgt "MMM voor beginners" in `CLAUDE.md`.
- **Niets over de eigen opzet van de maker.** Geen namen van Supabase-projecten, geen klantnamen en
  geen interne afspraken. Alles moet werken voor een onbekende lezer.
- **Supabase is optioneel.** Je gebruikt het alleen als je je modellen wilt bewaren.
- **Modal is bijna nooit nodig.** Je hebt het alleen nodig bij heel complexe modellen.

## Inhoudsopgave

### 1. Wat is mmm-ai? (bovenaan, prominent)
- Een kant-en-klare werkplaats om zelf een media mix model te maken met Claude Code in de browser.
  Je hoeft niet te programmeren of statistiek te kennen: Claude rekent en legt elke stap uit.
- Gebouwd op **PyMC** en **pymc-marketing**, open-source bibliotheken voor Bayesiaanse statistiek.
- Het model is een **Bayesiaans regressiemodel**: het geeft niet één getal, maar een bandbreedte van
  waarschijnlijke uitkomsten. Zo zie je ook hoe zeker de uitkomst is.

### 2. Waarom media mix modeling, en waarom nu?
- Door de cookiewetgeving en privacyregels (toestemmingsbanners, browsers die tracking blokkeren) kun
  je steeds minder webdata goed meten. Attributie per klik of per bezoeker wordt dus steeds minder
  betrouwbaar.
- Media mix modeling heeft geen cookies of gegevens per persoon nodig. Het werkt met totalen per week:
  hoeveel je per kanaal uitgaf, en hoeveel sales of leads je kreeg.
- Daarmee verdeel je je mediabudget op hoofdlijnen over je KPI (bijvoorbeeld sales of leads): welk
  deel van het resultaat komt door elk kanaal?
- Daarom is het weer populair. Grote partijen hebben er eigen open-source tools voor gemaakt.

### 3. Wat is media mix modeling? (heel kort, in gewone taal)
- De vraag: welk deel van mijn resultaten komt door elk marketingkanaal?
- Het idee: het model vergelijkt weken met veel en met weinig reclame, en houdt rekening met andere
  invloeden zoals seizoen, prijs en feestdagen.
- Twee begrippen in één zin elk:
  - **naijleffect (adstock):** reclame werkt nog een paar weken door;
  - **verzadiging (saturation):** elke extra euro levert minder op.
- Wat je eruit haalt:
  - wat elk kanaal oplevert, met een marge;
  - waar extra budget weinig meer doet;
  - hoe je het budget beter kunt verdelen.
- Wat het níet is: een exacte meting. Een brede marge betekent "nog onzeker". Een proef
  (experiment) kan het model sterker maken.

### 4. Wat heb je nodig?
- Een Claude-abonnement met toegang tot Claude Code op het web.
- Een GitHub-account.
- Je data: bij voorkeur twee jaar aan weekcijfers, met de uitgaven per kanaal en je resultaat (sales,
  leads, omzet). Excel of CSV is prima.
- Niet nodig: Python, statistiek of een eigen server.

### 5. Zo begin je (stap voor stap)
1. Kopieer de repository naar je eigen GitHub (de knop "Use this template", of een fork).
2. Open claude.ai/code en koppel je GitHub-repository aan een nieuwe sessie.
3. Typ `/mmm-starten`. Claude installeert de software (een paar minuten, alleen de eerste keer) en
   stelt je vragen.
4. Tip: oefen eerst met de meegeleverde **demodata**. Daarvan is de uitkomst bekend, dus je ziet dat
   het model het juiste antwoord terugvindt.
- Zo bewaar je de installatie, zodat een nieuwe sessie meteen klaar is (setupscript van de omgeving;
  Claude kan dat voor je doen).

### 6. Het proces: de 15 stappen
- Een tabel met de stappen uit `docs/stappenplan.md`, elk in één zin, plus wat jij bij die stap doet:
  0. het doel bepalen
  1. je data bekijken
  2. afspreken wat we meten
  3. de tabel maken
  4. de data controleren
  5. kennis van buiten zoeken
  6. andere invloeden kiezen
  7. verwachtingen vooraf vastleggen
  8. het model laten rekenen
  9. het rekenwerk controleren
  10. de voorspelling testen
  11. het model verbeteren
  12. resultaten en budget
  13. een proef plannen
  14. rapport en presentatie
- Leg het begrip **poort** uit: Claude stopt en gaat pas verder als jij akkoord geeft.
- Je kunt altijd stoppen en later verder. Claude weet waar je was.

### 7. Hoe Claude werkt: commando's, skills en agents
Leg dit uit met de vergelijking van een adviesteam.
- **Commando's:** de knoppen die je typt. Geef een korte lijst met de belangrijkste
  (`/mmm-starten`, `/mmm-voortgang`, `/mmm-rapporten`, `/mmm-presentatie`). Voor de rest verwijs je
  naar `.claude/commands/`.
- **Skills:** het naslagwerk dat Claude erbij pakt, zoals een handboek per onderwerp. Noem de
  groepen: data, model, controle, budget, proeven, rapporten, en de PyMC-kennis van PyMC Labs.
- **Agents:** specialisten die Claude inschakelt, elk in één regel:
  - projectleider: stuurt het geheel en bewaakt de poorten
  - databouwer: maakt van losse bestanden één nette tabel
  - modelbouwer: bouwt het model en laat het rekenen
  - controleur: keurt of het rekenwerk goed ging
  - verbeteraar: probeert varianten en kiest de beste
  - testontwerper: bedenkt proeven om het model sterker te maken
  - rapporteur: schrijft rapporten en presentaties
  - onderzoeker: zoekt kennis van buiten (benchmarks)
  - drie reviewers die alleen meelezen en niets veranderen

### 8. Wat gebeurt er onder de motorkap? (voor wie meer wil weten)
- PyMC en pymc-marketing in één alinea.
- Wat Bayesiaans betekent, in één alinea: je begint met een verwachting vooraf (een **prior**), de
  data stelt die bij, en je krijgt een bandbreedte terug.
- Hoe we toetsen of het model klopt: we laten het weken voorspellen die het niet kende.
- Vaste softwareversies voor betrouwbare uitkomsten; meer dan 600 automatische tests.
- Verder lezen: `docs/begrippen.md`.

### 9. Rekenkracht: meestal genoeg in de browser
- De meeste modellen rekenen gewoon in de sessie van Claude Code. Vóór elke berekening controleert
  Claude of dat past.
- Alleen bij heel complexe modellen (bijvoorbeeld veel regio's of heel veel varianten) raadt Claude
  **Modal** aan. Dat is betaalde rekenkracht in de cloud. Claude vraagt altijd eerst toestemming.

### 10. Je modellen bewaren (optioneel: Supabase)
- Standaard staat elk model in een eigen map per klant in de sessie.
- Let op: een cloudsessie wordt na een tijd opgeruimd.
- Wil je je modellen bewaren of delen met collega's? Koppel dan je eigen Supabase-project. Dat is
  optioneel. Er gaat alleen een samenvatting heen (stappen, afspraken, uitkomsten per kanaal), nooit
  de ruwe data.

### 11. Wat staat waar
- Een klein overzicht van de belangrijkste mappen: `.claude/`, `lib/`, `data/demo/`, `docs/`,
  `references/`, `tests/`.

### 12. Spelregels, privacy en licenties
- Zet geen echte klantdata in een openbare repository, en nooit wachtwoorden of sleutels.
- Herkomst en licenties: PyMC Labs (skills, agents en bewakers), en onderdelen die zijn afgeleid van
  een MIT-project. Zie `THIRD_PARTY.md`.

## Te doen vóór of tijdens het schrijven

De README belooft dat een onbekende de repository meteen kan gebruiken. Nu is de repository nog
ingericht op de eigen omgeving van de maker. Daarom moet er ook in de code iets veranderen:
- `CLAUDE.md`, de sessiestart-hook, `/mmm-starten` en `lib/mmm_ai/projecten.py` noemen een vast
  Supabase-project en tabellen met `website_mmm_`. Maak Supabase optioneel, met een eigen project en
  neutrale tabelnamen (bijvoorbeeld `mmm_`).
- Voeg een begeleide eerste setup toe (`/mmm-setup`): Python-omgeving, de keuze Supabase ja of nee,
  de omgeving bewaren en een proefrit.
- Haal de fictieve proefdata van de eigen organisatie (`data/udenhout/`) en klantspecifieke verwijzingen
  weg, of maak ze neutraal.
- Haal oude planningsdocumenten weg of werk ze bij (bijvoorbeeld `docs/plan-mmm-pymc-modal.md`).
- Zet de instelling "Template repository" aan op GitHub (dat doet de maker zelf).
