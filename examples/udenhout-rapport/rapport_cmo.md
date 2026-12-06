# Marketingbudget 2027 – wat werkt en wat verschuiven we

**Van den Udenhout · fictieve proefdata** · 6 december 2026 · model `2026-12-06_udenhout_final_B`
Voor: CMO / marketingleiding · Besluit nodig vóór 31 januari 2027

---

## In één alinea

Met hetzelfde budget (ongeveer € 1,0 miljoen per jaar voor de 7 betaalde kanalen) kunnen we waarschijnlijk iets meer leads halen. Daarvoor verschuiven we geld van radio, buitenreclame en YouTube naar de occasionplatforms (AutoScout24 + Marktplaats). We adviseren een voorzichtige stap: elk kanaal hooguit 25% omhoog of omlaag. Die stap levert naar verwachting zo'n **690 leads per jaar extra** op, ongeveer 1% van alle leads. Hoeveel het precies wordt, is onzeker: we zijn 90% zeker dat het tussen **40 en 1.470 extra leads** ligt. Het is dus vrijwel zeker positief, maar de opbrengst kan klein uitvallen. Een grotere verschuiving (±50%) lijkt meer op te leveren. Daarvoor is het bewijs voor radio en buitenreclame nog te dun. Daarom laten we die twee kanalen in 2027 in vaste blokken aan en uit gaan, en kijken we na een jaar opnieuw.

## Wat drijft de leads?

![Opbouw van de leads per week](figures/decomposition.png)

- **Ongeveer twee derde van de leads komt er hoe dan ook.** Dat zijn vaste klanten, loopklanten in de showroom, mond-tot-mondreclame en het seizoen. Het model schat dat aandeel op 65%. We zijn 90% zeker dat het tussen 49% en 79% ligt.
- **Ongeveer een derde komt door betaalde media en de nieuwsbrief.** Ongeveer driekwart daarvan komt uit twee kanalen: Google Search en de occasionplatforms.

## Wat kost een lead per kanaal?

De **kosten per lead (CPL)** zijn de uitgaven gedeeld door het aantal leads dat zonder dat kanaal níét was binnengekomen. De **kosten per extra lead** gaan over de volgende euro: wat kost één lead extra als we 10% meer uitgeven dan nu? Die zijn altijd hoger, omdat elk kanaal verzadigt: hoe meer je uitgeeft, hoe minder elke extra euro oplevert.

| Kanaal | Uitgaven per jaar | Leads per jaar door dit kanaal | Kosten per lead (90%-band) | Kosten per extra lead | Hoe zeker? |
|---|---|---|---|---|---|
| Occasionplatforms | € 242k | ~8.150 | **€ 30** (€ 22 – € 48) | € 71 | Smal: betrouwbaar |
| Google Search | € 273k | ~7.990 | **€ 34** (€ 18 – € 186) | € 82 | Breed aan de bovenkant |
| Display | € 58k | ~1.050 | € 55 (€ 23 – € 574) | € 85 | Breed |
| Meta | € 190k | ~3.040 | € 63 (€ 29 – € 524) | € 94 | Breed |
| YouTube | € 35k | ~260 | € 135 (€ 62 – € 1.466) | € 210 | Breed, waarschijnlijk duur |
| Buitenreclame | € 55k | ~130 | € 416 (€ 148 – € 6.694) | € 435 | Zeer breed, waarschijnlijk duur |
| Radio | € 147k | ~210 | € 684 (€ 232 – € 12.408) | € 770 | Zeer breed, waarschijnlijk duur |

De nieuwsbrief heeft geen mediabudget. Hij levert naar schatting ~610 leads per jaar op; we zijn 90% zeker dat het tussen ~110 en ~1.240 ligt.

**Hoe lees je dit?**
- **Occasionplatforms is het enige kanaal waar het model zeker over is.** Ook in het ongunstigste geval kost een lead er minder dan € 50.
- **Google Search is gemiddeld net zo goedkoop, maar onzekerder.** Het model kan niet goed scheiden welk deel van het merkzoeken door de andere media komt. Iemand die de radio hoort en daarna "Van den Udenhout" googelt, telt hier mee als Search-lead.
- **Radio en buitenreclame zijn volgens het model waarschijnlijk duur.** Zelfs het gunstigste eind van de band ligt boven € 140 per lead. Hard bewezen is het niet, omdat deze kanalen in de data weinig op en neer gingen. Radio deed in de cross-validation (de voorspeltoets waarbij we het model steeds een kwartaal laten voorspellen dat het niet kende) ook steeds een ander getal, tussen ~€ 300 en ~€ 700 per lead. Wél stabiel: in geen enkele voorspelronde kwam radio in de buurt van de online kanalen.

## Wat stellen we voor?

We hebben vier stapgroottes doorgerekend, allemaal bij hetzelfde totaalbudget:

| Stapgrootte (max. wijziging per kanaal) | Extra leads per jaar (90%-band) | Kans dat het beter is dan nu |
|---|---|---|
| Klein (±10%) | +310 (+40 – +620) | 99% |
| **Gemiddeld (±25%) – advies voor 2027** | **+690 (+40 – +1.470)** | 98% |
| Groot (±50%) | +1.210 (+400 – +2.170) | 99% |
| Agressief (0 tot 2×) | +2.020 | 99%, maar rekent buiten wat we ooit zagen |

**Waarom "gemiddeld" en niet "groot"?** Bij "groot" gaat radio met de helft omlaag. Het rekenmodel vindt dat veilig, maar dat oordeel rust op de aannames die we vooraf over radio hebben gedaan, niet op wat de data liet zien. We kiezen daarom eerst de stap die we kunnen terugdraaien. Gaat 2027 zoals verwacht, dan is "groot" de logische volgende stap.

**Verdeling bij "gemiddeld" (per jaar, afgerond):**

| Kanaal | Nu | 2027 | Verschil |
|---|---|---|---|
| Occasionplatforms | € 242k | € 303k | **+25% (+€ 61k)** |
| Google Search | € 273k | € 273k | gelijk |
| Meta | € 190k | € 188k | −1% |
| Display | € 58k | € 58k | gelijk |
| Radio | € 147k | € 110k | **−25% (−€ 37k)** |
| Buitenreclame | € 55k | € 42k | **−25% (−€ 14k)** |
| YouTube | € 35k | € 27k | **−25% (−€ 9k)** |

**Radio en buitenreclame in blokken.** We testen niet apart, maar plannen de inzet wel bewust: 4 weken aan, 4 weken uit, los van de andere kanalen. Het blijft ongeveer hetzelfde budget, alleen geconcentreerd in de aan-weken. Zo ziet het model eind 2027 wat er gebeurt als radio er wel of niet is. Dat kan het nu niet, en daar komt de brede band vandaan.

## Waar het advies op rust (en waar niet)

- **Het rekenwerk is betrouwbaar gegaan.** Alle technische controles zijn in orde (zie het rapport voor data-analisten).
- **Het model voorspelt goed.** We lieten het vier keer een kwartaal voorspellen dat het niet had gezien. Het zat er gemiddeld 5% naast in het aantal leads per week.
- **Het model ziet samenhang, geen bewezen oorzaak.** Er is nog geen experiment gedaan. Daardoor kan het model het effect van Google Search te hoog inschatten. Dat raakt dit advies weinig, want Search blijft gelijk. Het telt wel als iemand later wil voorstellen om Search te verhogen.
- **Dit is fictieve proefdata.** De uitkomsten laten zien hoe de werkwijze werkt. Het zijn geen echte cijfers van Van den Udenhout.

## Wat hebben we nodig?

De eigenaren zijn rollen. Vul de namen in voordat dit gedeeld wordt.

| Actie | Eigenaar | Datum |
|---|---|---|
| Besluit: verdeling "gemiddeld" voor 2027 akkoord | CMO | 31-01-2027 |
| Mediaplan 2027 met aan/uit-schema voor radio en buitenreclame (4 weken aan / 4 uit, los van andere campagnes) | Marketingmanager + mediabureau | 28-02-2027 |
| Uitbreiding occasionplatforms (+25%) inregelen | Online marketeer | 28-02-2027 |
| Leads en uitgaven per week blijven aanleveren in hetzelfde formaat | Data-analist | doorlopend, check 30-06-2027 |
| Tussenstand: klopt de leadstroom met de verwachting? | Data-analist | 31-07-2027 |
| Model opnieuw draaien op data t/m 2027 en besluit over stap "groot" | Data-analist + CMO | 31-01-2028 |
| (Optioneel) Search-test: 8 weken Search uit in 3 van de 6 vestigingen, om te meten hoeveel Search echt toevoegt | CMO beslist | vóór 30-06-2027 |

---
*Details en techniek: `rapport_data_analisten.md`. Budgetscenario's: `budget/budget_report.md`. Testplan: `testplan_udenhout.md`.*
