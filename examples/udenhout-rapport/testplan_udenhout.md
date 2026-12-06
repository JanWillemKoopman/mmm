# Testplan Van den Udenhout (fase 13) – concept

Datum: 2026-12-06 · Eindmodel: `2026-12-06_udenhout_final_B` · Fictieve proefdata.

## Waarom testen
Het model rust alleen op samenhang in de tijd. Bij radio, buitenreclame en YouTube is de bandbreedte zo breed
dat "duur" niet bewezen is. Bij Google Search is onduidelijk welk deel merkzoeken is dat door andere media komt.
Een test levert een meting op die het model niet kan geven, en wordt daarna in het model verwerkt
(`add_lift_test_measurements`).

## Hoe gevoelig is een regiotest met 6 vestigingen?
Gemeten met nep-tests op de historische leads per vestiging (3 vestigingen "test" vs 3 "controle", alle 20 mogelijke
indelingen, elk mogelijk tijdvenster, 12 weken voorperiode):

| Duur | Toevallige schommeling (sd) | Kleinste effect dat we betrouwbaar zien (MDE, 90% eenzijdig, power 80%) |
|---|---|---|
| 6 weken | 3,1% | ~6,6% |
| 8 weken | 2,8% | ~5,9% |
| 12 weken | 2,4% | ~5,0% |

De automatische berekening van agent-mmm gaf ~1%: te optimistisch, omdat de samenhang tussen voor- en testperiode
per vestiging (rho) op 1,0 uitkomt bij zo weinig en zo verschillend grote regio's. We gebruiken de nep-test-cijfers.

## Wat het model per kanaal verwacht (aandeel van alle leads, 2023–2025, 90%-band)
| Kanaal | Verwacht aandeel | Test zinvol met MDE ~5–6%? |
|---|---|---|
| Google Search (merk + generiek) | 13,1% [2,4% – 25,6%] | Ja |
| Meta | 5,0% [0,6% – 10,9%] | Grensgeval (alleen 12 weken) |
| Radio | 0,4% [0,0% – 1,0%] | Nee: effect te klein om te meten |
| Buitenreclame | 0,2% [0,0% – 0,6%] | Nee |
| YouTube | 0,4% [0,0% – 0,9%] | Nee |

Beslisgrens radio: om net zo rendabel te zijn als de volgende euro in Google Search (~€ 82 per extra lead) moet radio
(~€ 147k per jaar) ~1.800 leads per jaar opleveren, ~2,9% van alle leads. Een regiotest kan pas vanaf ~5–6% iets
zeggen, dus een radiotest kan die vraag niet beantwoorden.

## Voorstel
1. **Test 1 – Google Search uit in 3 van de 6 regio's, 8 weken** (buiten kerst en grote showroomacties).
   - Verwacht vooraf: leads in testregio's ~13% lager dan zonder pauze (90%-band 2–26%).
   - Kleinste meetbare effect ~6%.
   - Beslisregel: daling ≥ 10% → model bevestigd, Search behouden/verhogen; daling < 6% → Search (vooral merk)
     krijgt te veel krediet, budget naar elders en radio/buitenreclame opnieuw bekijken.
   - Risico: grofweg 13% × helft van de leads × 8 weken ≈ 600 leads minder, tegen ~€ 75k minder uitgaven.
   - Goedkopere variant: alleen merkzoeken uit (test het "vangt vraag af"-probleem rechtstreeks).
2. **Radio en buitenreclame: geplande variatie in plaats van een test.** Zet ze in 2027 in vaste blokken aan en uit
   (bijv. 4 weken aan, 4 weken uit), los van de andere kanalen. Het model krijgt zo schone variatie en na een jaar
   wordt de bandbreedte smaller. Combineert met het advies "−25%".
3. **Meta**: optioneel later, alleen als 12 weken uitzetten in 3 regio's acceptabel is.

## Besluit (gebruiker, 2026-12-06)
Geen test in 2027. Wel geplande variatie: radio en buitenreclame in vaste blokken aan/uit (bijv. 4 weken aan, 4 weken uit),
los van andere kanalen, gecombineerd met het budgetadvies (−25%). Na een jaar opnieuw modelleren.
De Search-test (test 1) blijft beschreven en uitvoerbaar; het risico dat Google Search (merkzoeken) te veel krediet krijgt,
blijft open en staat als kanttekening in het rapport.
