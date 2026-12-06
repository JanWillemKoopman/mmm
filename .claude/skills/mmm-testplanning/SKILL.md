---
name: mmm-testplanning
description: |
  De roadmap van experimenten maken: welke incrementaliteitstests je draait, in welke volgorde, welke uitkomst je van elke test verwacht, hoe je hem uitvoert en hoe hij terugvloeit in het model. Gebruik bij de vraag welke experimenten je moet draaien, hoe je tests prioriteert, of een voorgestelde test genoeg power heeft, hoeveel geo's of weken er nodig zijn, of hoeveel omzet een test op het spel zet.
---

# De roadmap van experimenten

Een MMM zonder experiment is een redenering op basis van correlatie. De roadmap lost dat op: een
gerangschikte reeks tests, met genoeg power en met bekende kosten, elk met een vooraf vastgelegde
verwachting en een weg terug naar het model.

---

## 1. De fout die dit voorkomt

De meeste mediatests die worden gedraaid, kunnen het effect waar ze naar zoeken niet zien. De test
levert niets op, dat niets wordt gelezen als "het kanaal doet niets", en budget verschuift op bewijs
dat er nooit was.

Dat is vooraf te weten, in een middag, uit het aantal geo's en de ruis in de uitkomst. **Een test met
te weinig power is erger dan geen test**, omdat hij valse zekerheid in de verkeerde richting maakt.
Zeg dat, en zeg wat het zou oplossen.

---

## 2. Meet de ruis voordat je iets ontwerpt

```python
from mmm_ai.experiments import (
    estimate_geo_cv, estimate_pre_period_correlation, estimate_period_cv,
)

cv  = estimate_geo_cv(panel, geo_column="geo", target_column="revenue")
rho = estimate_pre_period_correlation(panel, geo_column="geo",
                                      target_column="revenue", date_column="date")
```

`rho`, de correlatie tussen de uitkomst van elke geo in de voorperiode en in de testperiode, is de
belangrijkste invoer voor de power van een geo-test, en je kunt hem meten uit het panel dat je al
hebt. Marktgroottes zijn stabiel, dus hij ligt meestal boven 0,9.

**Daarom is de voorperiode niet optioneel.** Corrigeren voor de voorperiode (CUPED, of een
difference-in-differences tegen een gematchte voorperiode) maakt de overgebleven ruis
`sqrt(1 - rho²)` keer zo klein. Bij rho = 0,9 halveert dat het kleinste zichtbare effect ruim, gratis,
en dat is meestal veel meer waard dan geo's toevoegen die je niet hebt. Achteraf is het ook niet te
reconstrueren: de voorperiode moet zijn vastgelegd voordat de inkoop verandert.

---

## 3. Power

```python
from mmm_ai.experiments import geo_lift_mde, required_geos_for_mde, holdout_mde

mde = geo_lift_mde(n_treatment=20, n_control=20, cv=cv,
                   pre_period_correlation=rho, duration_periods=8)
```

**Geo-ontwerpen.** Het kleinste zichtbare effect schaalt met `sqrt(1/n_t + 1/n_c)`, dus twee keer zo
veel geo's levert ongeveer 30% op: echt, maar duur, en meestal de knop die het minst beschikbaar is.

**Langer testen helpt, maar minder dan `1/sqrt(n)`.** De residuen hangen in de tijd samen: een markt
die in week één warm loopt, loopt in week twee meestal nog steeds warm. Bij AR(1)-achtige samenhang is
de effectieve steekproefgrootte `n / (1 + (n-1)φ)`. Bij φ = 0,3 levert acht weken 38% minder ruis op,
niet de 65% die je bij onafhankelijkheid zou verwachten. Wie ontwerpt alsof de weken onafhankelijk
zijn, krijgt stilletjes een test met ongeveer de helft van de power uit het plan.

**Eenzijdig is de standaard.** Mediatests vragen "hielp het". Tweezijdig toetsen maakt het benodigde
effect ongeveer 15% groter, zonder dat het iets verandert aan wat het bedrijf beslist.

**Holdouts in de tijd hebben een voorperiode nodig.** Zonder vergelijkingsvenster is niets te
schatten, hoe groot de steekproef ook is: dat is een ontwerpfout, geen ontwerp met te weinig power.
Moet de vergelijking komen uit markten of producten die niet zijn geraakt, dan is dat een synthetic
control: een ander en beter ontwerp.

---

## 4. Het verwachte effect, en de korting voor carryover

```python
from mmm_ai.experiments import expected_lift_from_share

expected = expected_lift_from_share(contribution_share=0.12, holdout_fraction=1.0)
```

Denk je dat een kanaal 12% van de verkoop oplevert en zet je het helemaal uit, dan zou een perfecte
test 12% daling laten zien. Maar **de carryover van vóór de test werkt tijdens de test door**, dus een
kort venster meet minder dan het effect op lange termijn. Dit negeren is een gebruikelijke manier om
een test te ontwerpen die 15 tot 30% te weinig power heeft.

Vergelijk het verwachte effect met het kleinste zichtbare effect. Is het verwachte kleiner, dan is de
test geblokkeerd en moet het rapport zeggen wat hem zou deblokkeren: meer geo's, een langer venster,
een groter deel in de holdout, of een betere covariaat uit de voorperiode.

---

## 5. Prioriteren

**Prioriteit = geld op het spel × hoe weinig we weten × hoe zuiver het te testen is.**

* **Geld op het spel**: het aandeel van het kanaal in de spend. Een kanaal van 2% testen is zelden
  een kwartaal meetcapaciteit waard.
* **Hoe weinig we weten**: de breedte van het posterior-interval ten opzichte van de puntschatting.
  Een kanaal dat al precies gemeten is, is het testen niet waard, hoe groot het ook is; een kanaal
  waarvan het interval van 0,5 tot 5,0 loopt, is helemaal niet gemeten. Zolang er nog geen model is,
  zijn kanalen die altijd aan staan standaard het slechtst te onderscheiden.
* **Hoe zuiver het te testen is**: een kanaal dat niet per geo in te kopen is, is minder waard omdat
  alleen een veel zwakker ontwerp mogelijk is. Een kanaal waarvan uitzetten een risico voor het merk
  is, wordt vaker binnen de organisatie tegengehouden dan dat het statistisch mislukt.
* **Een eerder experiment verlaagt de prioriteit.** Een tweede test op een kanaal dat al een anker
  heeft, levert minder op dan een eerste test op een kanaal zonder anker.

Deze rangorde zet vaak **brand search bovenaan**: groot, altijd aan, bijna nooit gevarieerd, en het
kanaal waar model en werkelijkheid het vaakst van elkaar verschillen.

---

## 6. De roadmap bouwen

```python
from mmm_ai.experiments import ChannelTestCandidate, build_roadmap, render_roadmap

roadmap = build_roadmap(candidates, n_geos_available=40, geo_cv=cv,
                        pre_period_correlation=rho, duration_periods=8)
```

**Na elkaar, niet tegelijk.** Twee geo-tests die tegelijk in overlappende markten lopen, verstoren
elkaars controlegroep. Verhoog `max_concurrent` alleen als de tests elk andere geo's gebruiken.

---

## 7. Wat elk plan moet bevatten

**Een vooraf vastgelegde verwachting.** Wat het huidige model voorspelt, opgeschreven *voordat* de
test loopt. Een test zonder voorspelling kan niet verrassen en leert dus niets. Is er nog geen model
gefit, zeg dat dan in plaats van een verwachting te verzinnen.

**Wat ons van mening zou doen veranderen, in beide richtingen.** Een uitkomst rond nul zegt dat het
kanaal minder extra oplevert dan het model denkt. Een uitkomst ver boven de verwachting zegt dat het
model een deel van het effect van dit kanaal ergens anders neerlegt: meestal bij een kanaal waarmee
het samenhangt, of bij de baseline.

**Uitvoering die precies genoeg is om over te dragen.**

1. Stratificeer op het niveau van de uitkomst *en* op de eigen spend van het kanaal, en loot daarna
   binnen de strata. Markten met de hand kiezen is hoe een test het antwoord krijgt dat iemand al
   wilde.
2. Leg de voorperiode vast voordat je aan de inkoop komt.
3. Zet het kanaal uit en **verander niets anders**: geen nieuwe creatie, geen actie, geen budget naar
   andere kanalen om te "compenseren". Compenserende spend is de meest voorkomende manier waarop een
   mediatest wordt verpest.
4. Controleer tijdens de test dat het kanaal echt uit staat: haal in week één de levering per geo op.
   Half uitgezet ziet er precies uit als een zwak effect.
5. Houd het hele venster vol, ook als de eerste cijfers slecht lijken. Vroeg stoppen op een
   ruisige meting is hoe een test een verhaaltje wordt.
6. Analyseer met difference-in-differences of CUPED tegen de voorperiode. **Meld de lift met zijn
   standaardfout**, niet alleen een p-waarde: het MMM heeft de onzekerheid nodig om tegen te
   kalibreren, en een puntschatting zonder foutmarge is onbruikbaar.

**De risico's benoemd.** Overloop (spillover) naar controlemarkten uit aangrenzende gebieden en
landelijke media; carryover binnen het venster; acties of concurrenten die maar in één groep spelen.

**De weg terug naar het model.** `add_lift_test_measurements` in pymc-marketing, ROI-priors in
Meridian, `calibration_input` in Robyn. Controleer na het opnieuw fitten dat het kanaal richting de
test is bewogen, *en* dat de andere kanalen het verschil niet stilletjes hebben opgevangen: de
bijdragen moeten optellen, dus wie één kanaal vastzet, duwt tegen alle andere.

---

## 8. Vragen die de roadmap meer bepalen dan de statistiek

* **Hoeveel omzet wil het bedrijf maximaal op het spel zetten, en wie tekent daarvoor?** Elk
  ontwerp ruilt omzet in voor informatie, en die ruil is een zakelijke beslissing.
* **Welke periodes in de kalender zijn taboe?** Piekverkoop, een lancering, een seizoenspiek. Dit
  beperkt de roadmap meestal meer dan power.
* **Wie voert het uit, en kan diegene echt per geo uitzetten?** Sommige inkoopplatforms en sommige
  bureaucontracten maken dat onmogelijk.
* **Welke beslissing verandert door de uitkomst?** Een test waarvan de uitkomst niets verandert,
  moet niet draaien, hoe zuiver het ontwerp ook is.

---

## 9. Als er geen geo-panel is

* **Matched market**: kies paren van vergelijkbare markten en behandel er één van elk paar. Zwakker,
  maar werkbaar met al tien paren.
* **Switchback**: wissel in de tijd af tussen aan en uit. Alleen voor kanalen met een snelle
  reactie; nutteloos bij een lange carryover.
* **Ghost ads / PSA-controle**: ingebouwd in het platform, zuiver, maar alleen beschikbaar op
  sommige platforms en alleen voor de eigen ruimte van dat platform.
* **Synthetic control**: bouw een tegenfeitelijk verloop uit producten, regio's of categorieën die
  niet zijn geraakt. Beter dan een simpele voor/na-vergelijking, en de juiste uitwijk voor een
  landelijk kanaal.
* **Een natuurlijk experiment dat al in de data zit**: een onbedoelde stille periode, een
  budgetstop, een voorraadtekort, een storing van een platform. Die zijn gratis en worden vaak over
  het hoofd gezien. Vraag wat er vorig jaar misging.

---

## Verwante skills

`mmm-testen-en-kalibreren` voor de theorie van het ontwerp en de kalibratie per framework.
`mmm-oorzaak-en-gevolg` voor wat een test eigenlijk aantoont.
`mmm-regiomodel` voor de panelstructuur waar geo-ontwerpen van afhangen.
`mmm-validatie` voor de plaats van experimenten in de rangorde van bewijs.
