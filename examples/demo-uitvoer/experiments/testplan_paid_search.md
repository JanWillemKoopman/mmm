# Testplan: paid search uitzetten (CONCEPT met dummy-invulling)

> **Let op:** alles met het label *dummy* is verzonnen om het plan compleet te maken. Het zijn geen echte afspraken. Vervang ze door de echte waarden zodra er een echte opdrachtgever is. De modelcijfers komen uit run `2026-12-06_final_alldata` en `roadmap_13w.md`.

## In één alinea

We zetten paid search 13 weken helemaal uit en kijken hoeveel omzet er verdwijnt. Het model zegt: ongeveer 26% (90% zeker tussen 23% en 31%). De test kan een daling zien vanaf 9,6%, dus als het model klopt, zien we het duidelijk. Is de daling veel kleiner, dan overschat het model paid search. Is hij veel groter, dan schrijft het model werk van andere kanalen aan paid search toe.

## Afspraken (dummy)

| Vraag | Antwoord (dummy) | Waarom dit verstandig is |
|---|---|---|
| Eigenaar | Marketingmanager voert uit, directie tekent af | Een landelijke uitzetting kost omzet; dat is een zakelijke beslissing |
| Maximaal toegestaan omzetverlies | € 400.000 over de testperiode | Iets boven het model-scenario (€ 396.000 bij volledig uit) |
| Verboden periodes | Black Friday- tot en met kerstweken, de week van een grote actie, de weken rond een productlancering | Dan loopt de omzet door andere oorzaken sterk op of neer en is de test niet te lezen |
| Voorperiode (rustig, geen wijzigingen) | 26 weken: 4 september 2023 t/m 3 maart 2024 | Hoe langer de voorperiode, hoe beter we de normale omzet kennen (dit maakt de test gevoeliger) |
| Testperiode | 13 weken: 4 maart t/m 2 juni 2024 | Valt buiten de piekperiodes in de demodata |
| Nameting | 4 weken erna blijven meten | Paid search werkt na (adstock): de omzet kan nog even doorlopen of terugkomen |

## Wat het model verwacht (vooraf vastleggen!)

Dit schrijven we op **vóór** de test begint, zodat de uitkomst ons iets kan leren.

| | Verwachting |
|---|---|
| Omzetdaling tijdens de test | **26,2%** (90% zeker tussen 22,7% en 30,5%) |
| Wat dat betekent in ROAS (omzet per euro) | 2,0 (tussen 1,74 en 2,33) |
| In euro's | ongeveer € 338.000 minder omzet over 13 weken, tegenover € 198.000 minder uitgegeven aan paid search. Per saldo kost de test dus ongeveer € 140.000 aan omzet min besparing, als het model klopt |
| Kleinste daling die de test kan opsporen | 9,6% |

De 26,2% ligt na een correctie voor het doorwerken van eerdere campagnes (15% van het effect loopt nog door in de eerste weken).

## Hoe lezen we de uitkomst?

| Gemeten omzetdaling | Wat het betekent | Wat we doen |
|---|---|---|
| 23% tot 31% | Het model had gelijk | Behoud het advies om paid search 8% te verlagen; het rendement is bevestigd |
| Onder 10% | Paid search is veel minder waard dan het model denkt | Het model zet te veel op paid search; verlaag het budget bovenop de 8%, en pas het model aan met deze meting |
| Tussen 10% en 23% | Paid search is minder waard dan gedacht, maar niet nul | Meting als calibratie in het model stoppen; budgetadvies opnieuw draaien |
| Boven 31% | Het model rekent werk van andere kanalen of de basis aan paid search toe | Eerst onderzoeken welk kanaal te hoog of te laag staat voordat er budget schuift |

## Zo voeren we het uit

1. 26 weken geen andere wijzigingen in de media of acties plannen; alles wat toch gebeurt, noteren.
2. Paid search landelijk uitzetten voor 13 weken. Andere kanalen zo laten.
3. Elke week noteren: acties, concurrentie, nieuws, uitval van de website.
4. Na afloop de omzet vergelijken met wat we verwachten zónder uitzetting, volgens het model met seizoenspatroon (niet alleen met de weken ervoor).
5. De uitkomst invoeren als calibratie en het model opnieuw fitten. Controleren of paid search richting de meting beweegt en of andere kanalen het verschil niet stilletjes overnemen.

## Risico's

- **Geen controlegroep.** Alles wat in dezelfde 13 weken anders is (een actie, het weer, een concurrent) zit in de uitkomst. Daarom de dagboekregel in stap 3.
- **Merkschade.** Landelijk volledig uitzetten kan gevolgen hebben na de test (concurrenten nemen zoekverkeer over).
- **Seizoen.** De demodata heeft een sterk seizoenspatroon; het kan groter zijn dan het effect. Daarom is de voorperiode lang.

## Plan B: halveren in plaats van uitzetten (dummy-alternatief)

Als directie volledig uitzetten te risicovol vindt: de besteding 13 weken halveren.
- Verwachte omzetdaling: ongeveer 11,9% (tussen 10,9% en 12,9%), berekend uit de responscurve met dezelfde correctie van 15%.
- De test kan vanaf 9,6% iets zien. Het is dus nog net op te sporen, maar de marge is veel kleiner.
- Voordeel: het kost ongeveer de helft aan omzet. Nadeel: een kleinere uitkomst is lastiger te scheiden van gewone schommelingen.

## Wat niet is gedaan

Niet gecontroleerd: of de besteding in de test echt volledig nul kan zijn (zoekcampagnes met merknamen), of paid search in de praktijk per regio is in te kopen (dan is een regiotest veel sterker), en wat de brutomarge is (dan kan de kosten-batenafweging anders uitvallen). Alles hierboven in euro's is omzet, geen winst.
