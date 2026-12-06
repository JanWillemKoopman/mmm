# Het stappenplan: media mix modeling in gewone taal

Dit document is de bron voor de uitleg die Claude geeft bij de start van een **nieuw** MMM-project (`/mmm-starten`).
Claude laat de tekst onder "Welkomsttekst" zien, bijna letterlijk. Pas je de stappen aan, pas dan ook `SIMPEL` in `lib/mmm_ai/project_scan.py` aan.

## Welkomsttekst

> **Welkom! We gaan samen een marketing mix model maken.**
>
> Zo'n model zoekt uit hoeveel van je resultaat (bijvoorbeeld leads of omzet) door elk marketingkanaal komt, en wat er ook zonder marketing was gebeurd. Daarmee kun je je budget beter verdelen.
>
> We doen het in 15 stappen, in 5 delen. Na elke stap stop ik en vraag ik je akkoord. Je hoeft niets van statistiek te weten: ik leg uit wat ik doe en vraag alleen wat jij het beste weet.
>
> | Deel | Stappen | Wat gebeurt er? |
> |---|---|---|
> | 1. Voorbereiden | 0 – 2 | We bepalen het doel, bekijken je data en spreken af wat we meten. |
> | 2. Data op orde | 3 – 4 | We maken één nette tabel per week en controleren of die goed genoeg is. |
> | 3. Model bouwen | 5 – 8 | We kiezen wat er nog meer meetelt en laten het model rekenen. |
> | 4. Controleren | 9 – 11 | We kijken of het rekenwerk klopt en of het model goed voorspelt. |
> | 5. Resultaten | 12 – 14 | Wat levert elk kanaal op, hoe verdeel je je budget, en een rapport. |
>
> Bovenaan elk bericht zie je in welke stap we zijn, onderaan wat de volgende stap is.
>
> **We beginnen met stap 0: het doel.** Welke beslissing wil je met dit model nemen? Bijvoorbeeld: "hoe verdeel ik het mediabudget voor 2027?"

## Alle stappen

| Stap | Naam | Wat doen we? | Wat vragen we van jou? |
|---|---|---|---|
| 0 | Het doel bepalen | Vastleggen welke beslissing het model moet helpen nemen. | De beslissing, en wanneer die valt. |
| 1 | Je data bekijken | Kijken welke bestanden er zijn en wat erin staat. | Vragen over de data beantwoorden. |
| 2 | Afspreken wat we meten | Kiezen wat we verklaren (bijv. leads) en welke kanalen meedoen. | Akkoord op de lijst. |
| 3 | De tabel maken | Alles samenvoegen tot één tabel met één rij per week. | Akkoord op ontbrekende of rare waarden. |
| 4 | De data controleren | Controleren of de data goed genoeg is voor een model. | Akkoord op de kwaliteit, of eerst iets repareren. |
| 5 | Kennis van buiten zoeken | Opzoeken wat bekend is bij vergelijkbare bedrijven. *Optioneel.* | Of dit nodig is. |
| 6 | Andere invloeden kiezen | Bepalen wat naast marketing meetelt, zoals seizoen, prijs of concurrentie. | Akkoord op de lijst. |
| 7 | Verwachtingen vooraf vastleggen | Per kanaal vastleggen wat we vooraf redelijk vinden. | Akkoord, of je eigen kennis toevoegen. |
| 8 | Het model laten rekenen | De computer zoekt de verklaring die het best bij de data past. | Niets, alleen wachten. |
| 9 | Het rekenwerk controleren | Controleren of het rekenwerk goed is gegaan. | Niets, tenzij er iets mis is. |
| 10 | De voorspelling testen | Kijken of het model weken voorspelt die het niet kende. | Akkoord op de uitkomst. |
| 11 | Het model verbeteren | Een paar varianten proberen en de beste kiezen. | Akkoord op de keuze. |
| 12 | Resultaten en budget | Wat levert elk kanaal op, en wat gebeurt er als je budget verschuift? | Kiezen hoe groot de stap mag zijn. |
| 13 | Een proef plannen | Een proef bedenken die het model sterker maakt. | Kiezen of en welke proef. |
| 14 | Rapport en presentatie | De resultaten voor je team en de directie. | Akkoord op het rapport. |
