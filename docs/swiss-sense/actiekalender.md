# Actiekalender Swiss Sense (Nederland)

*Ronde 1, 17 december 2026. De codes [B1] enzovoort verwijzen naar `bronnenregister.md`.*

## Conclusie

**Bij Swiss Sense is er vrijwel altijd korting.** Het gaat om een vaste "tot 50% korting" met daarbovenop wisselende extra acties.
Voor het model is dus niet de vraag *of* er actie is, maar **hoe diep de korting is en welke extra actie er bovenop komt**.

De precieze actiekalender voor 2023 tot en met 2026 hebben we nog niet kunnen reconstrueren. De beste bron daarvoor, het webarchief met oude versies van de website, is vanuit deze omgeving geblokkeerd. Hieronder staat wat we wel weten, en een voorstel voor de kalender met de labels erbij.

## Wat we weten

| Actie | Wat | Wanneer | Bron | Label |
|---|---|---|---|---|
| Vaste korting | "Tot 50% korting" op boxsprings, 15 tot 70% op beddengoed | Vrijwel doorlopend | [B1], een externe review noemt het een bijna permanente actiebanner | Bevestigd voor december 2026, afgeleid voor eerdere jaren |
| Extra korting in euro's | "Tot € 750 extra korting" op snel leverbare boxsprings, "40% + € 750 extra korting" | Wisselend, data onbekend | [B1][B14] | Bevestigd dat het bestaat |
| Korting bij een winkelafspraak | € 75 tot € 200 extra korting op boxsprings en bedden, alleen bij aankoop in de winkel | Wisselend, data onbekend | [B14] | Bevestigd dat het bestaat. Past bij het winkelmodel. |
| Online Koopavond | "Profiteer alleen vanavond van online Koopavond Deals" | Losse avonden, hoe vaak is onbekend | [B1] | Bevestigd dat het bestaat |
| 1+1 gratis | Op veel hoofdkussens en dekbedovertrekken | December 2026, verder onbekend | [B1] | Bevestigd (momentopname) |
| Black Friday | Tot 50% korting met "extra korting" erbovenop (40% + 20% extra; in Duitsland 50% + 10% extra). Geldt in de winkel én online. Een eigen folder. | Rond Black Friday (in 2026: 27 november) | [B13][B14][B15] | Bevestigd voor 2026 |
| Wekelijkse folder | Elke week een nieuwe folder met aanbiedingen | Vrijwel wekelijks in 2026 | [B13] | Bevestigd voor 2026 |
| Wintersale, zomersale, jubileum | Niet gevonden | – | – | Onbekend |

## Voorstel voor de kalender in de synthetische data

Elke regel hieronder is een **aanname** (zie `aannames.md`, A5), gebaseerd op het gangbare ritme in de woonbranche en op wat we hierboven wel zagen. Ze moeten worden gecontroleerd zodra het webarchief of de advertentiebibliotheken bereikbaar zijn.

| Periode | Actie | Kortingsdiepte (voorstel) |
|---|---|---|
| Hele jaar | Vaste korting | 30 tot 50% |
| Januari (3 à 4 weken) | Januarisale / uitverkoop | Vaste korting + extra korting in euro's |
| Maart en april | Voorjaarsactie (samen met een tv-golf) | + extra korting |
| Juni en juli | Zomeractie | + extra korting |
| September en oktober | Najaarsactie (samen met een tv-golf) | + extra korting |
| Eind november (1 à 2 weken) | Black Friday en Cyber Monday | Maximaal: vaste korting + 10 tot 20% extra |
| Eind december | Eindejaarsdeals | + extra korting |
| Een paar keer per kwartaal | Online Koopavond (één avond) | Alleen online |

**In de data** wordt dit:
- `korting_basis_pct`: de vaste korting, die langzaam schommelt;
- `extra_actie`: welke extra actie er die week loopt;
- `extra_korting_pct`: hoe diep die extra korting is.

Zo kan het model het effect van de korting scheiden van het effect van de reclame die er tegelijk loopt.
