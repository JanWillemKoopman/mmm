# Begrippenlijst Media Mix Modeling

Voor data-analisten zonder ervaring met MMM of Bayesiaanse statistiek.
Per begrip: **wat het is**, **waarom het ertoe doet** en, waar dat van toepassing is, **waar je op let**.
De Engelse term staat erbij, zodat je hem herkent in de uitvoer en kunt opzoeken.

---

## 1. Het model zelf

### Media Mix Model (MMM)
- **Wat:** een regressiemodel dat de omzet (of het aantal leads of verkopen) per week verklaart uit de uitgaven per marketingkanaal, plus factoren als seizoen, prijs en feestdagen.
- **Waarom:** het laat zien wat elk kanaal echt oplevert, ook zonder klikdata of cookies. Het werkt op geaggregeerde weekcijfers.
- **Let op:** een MMM meet samenhang in het verleden. Dat dit ook oorzaak en gevolg is, is een aanname. Echte tests (zie *lift test*) maken het sterker.

### Bayesiaans model (Bayesian)
- **Wat:** een manier van rekenen waarbij je begint met een redelijke verwachting (de *prior*) en die bijstelt met de data (wordt de *posterior*). De uitkomst is geen los getal maar een **bandbreedte** van waarschijnlijke waarden.
- **Waarom:** marketingdata zijn vaak te beperkt om alles eenduidig te schatten. Met priors kun je vakkennis meegeven, en de bandbreedte laat eerlijk zien hoe zeker het model is.

### Prior (startaanname)
- **Wat:** wat we vóór het zien van de data redelijk vinden. Bijvoorbeeld: "het effect van radio dooft na ongeveer 2 weken uit" of "een ROAS boven de 20 is onwaarschijnlijk".
- **Waarom:** priors voorkomen onzinnige uitkomsten, zoals een negatief effect van reclame of een ROAS van 500.
- **Let op:** als de data weinig informatie bevatten, bepaalt de prior een groot deel van de uitkomst. Het model meldt dat dan.

### Posterior (uitkomst)
- **Wat:** de bijgestelde verwachting ná het zien van de data. Alle getallen in de resultaten (ROAS, bijdrage per kanaal) komen hieruit.
- **Let op:** wijkt de posterior nauwelijks af van de prior, dan heeft het model van dat onderdeel weinig geleerd.

### Interval / bandbreedte (credible interval, HDI)
- **Wat:** het bereik waarbinnen de werkelijke waarde waarschijnlijk ligt. "ROAS 2,0 (90%-interval 1,7 – 2,4)" betekent: we zijn 90% zeker dat de ROAS tussen 1,7 en 2,4 ligt.
- **Waarom:** een smal interval betekent een betrouwbare schatting. Een breed interval betekent dat de data het niet precies kunnen zeggen.
- **Let op:** neem nooit alleen het gemiddelde over in een rapport, maar altijd het interval erbij.

### Spec (`spec.yaml`)
- **Wat:** het projectbestand met alle keuzes: welk bedrijf, welke kanalen, welke controles en welk doel (omzet of leads). Alle stappen lezen hieruit.

### Poort (gate)
- **Wat:** een moment in het stappenplan waarop het werk stopt tot jij akkoord geeft. Bijvoorbeeld: "de data zijn gecontroleerd, wil je verder naar het model?"

---

## 2. Hoe het model reclame-effecten beschrijft

### Bijdrage (contribution)
- **Wat:** het deel van de omzet dat het model toeschrijft aan een kanaal, de basis of een controle. Alles samen telt op tot de totale omzet.

### Basisomzet (baseline, intercept)
- **Wat:** de omzet die je ook zonder reclame zou hebben: vaste klanten, merkbekendheid, de winkel op de hoek.
- **Let op:** een heel lage of negatieve basisomzet is een waarschuwingssignaal. Dan krijgen de mediakanalen waarschijnlijk te veel krediet.

### ROAS (return on ad spend)
- **Wat:** gemiddelde opbrengst per uitgegeven euro. ROAS 3,5 betekent dat elke euro gemiddeld € 3,50 omzet opleverde.
- **Let op:** dit is het **gemiddelde** over alle uitgaven, niet wat de volgende euro oplevert (zie *mROAS*).

### mROAS (marginale ROAS)
- **Wat:** wat de **volgende** euro oplevert bij het huidige budget.
- **Waarom:** dit getal is nodig voor budgetbeslissingen. Een kanaal kan een hoge gemiddelde ROAS hebben terwijl extra geld weinig oplevert, omdat het al verzadigd is.

### Naweeffect (adstock, carryover)
- **Wat:** reclame werkt na. Een tv-spot van deze week zorgt ook volgende week nog voor verkopen. Het model spreidt het effect daarom over een aantal weken.
- **Termen:** *halfwaardetijd* is na hoeveel weken de helft van het effect is uitgewerkt. `l_max` is het maximum aantal weken dat het model laat meetellen. `alpha` is de parameter die de snelheid van uitdoven bepaalt.

### Verzadiging (saturation, diminishing returns)
- **Wat:** elke extra euro levert minder op dan de vorige. Bij 1.000 euro per week werkt een kanaal goed; bij 100.000 euro bereik je vooral dezelfde mensen opnieuw.
- **Termen:** `lam` bepaalt hoe snel een kanaal verzadigt, `beta` hoe groot het effect maximaal is. Een *responscurve* is de grafiek van uitgaven tegenover opbrengst.

### Controlevariabele (control)
- **Wat:** iets anders dan reclame dat de omzet beïnvloedt: prijs, acties, feestdagen, weer, concurrentie.
- **Waarom:** laat je die weg, dan krijgt reclame onterecht het krediet. Een kerstpiek wordt dan bijvoorbeeld toegeschreven aan de kerstcampagne.

### Seizoen (seasonality, Fourier-termen)
- **Wat:** het vaste jaarpatroon in de omzet. Het model beschrijft dat met een paar golfbewegingen (*Fourier-termen*). Meer golven betekent een grilliger patroon, maar ook meer kans op overfitting.

### Trend en knots
- **Wat:** een langzame verschuiving in de basisomzet over de jaren heen. Meridian gebruikt hiervoor *knots*: punten in de tijd waarop de basis mag veranderen.

### Lift test / experiment / kalibratie
- **Wat:** een echte proef, zoals een kanaal een paar weken uitzetten in één regio en vergelijken met de rest. *Kalibratie* betekent dat de uitkomst van zo'n test in het model wordt meegenomen.
- **Waarom:** dit is het sterkste bewijs dat een kanaal echt werkt. Het maakt het model veel betrouwbaarder.

### Samenhang tussen kanalen (multicollineariteit, VIF)
- **Wat:** als kanalen altijd tegelijk aan en uit gaan, kan het model niet zien welk kanaal wat doet. De *VIF* meet dit. Boven ongeveer 5 is er een probleem, boven 10 een groot probleem.

### Geo / panel
- **Wat:** data per regio of land in plaats van alleen landelijk. Meer data, en het model kan regio's van elkaar laten leren.

---

## 3. Het rekenen (fitten)

### Fitten / samplen (fit, sampling, MCMC, NUTS)
- **Wat:** de computer probeert duizenden mogelijke combinaties van waarden uit en houdt vooral de combinaties die goed bij de data passen. Die verzameling vormt de posterior. *MCMC* is de naam van de methode, *NUTS* het specifieke algoritme.
- **Waarom:** zo ontstaan de bandbreedtes. Het kost rekentijd. Is een model te zwaar voor de sessie, dan raadt Claude Modal aan (extra rekenkracht in de cloud, betaald per minuut).

### Keten, trekkingen, opwarmen (chains, draws, tune)
- **Wat:** het rekenwerk loopt meestal 4 keer los van elkaar (4 **ketens**). Elke keten "warmt eerst op" (**tune**): die stappen worden weggegooid. Daarna bewaart hij een aantal **trekkingen** (**draws**), bijvoorbeeld 2000.
- **Waarom:** als 4 losse ketens op hetzelfde uitkomen, is dat een sterk teken dat het rekenwerk klopt.

### Profiel: snel of definitief (quick / final)
- **Snel:** weinig trekkingen, om te verkennen.
- **Definitief:** veel trekkingen, voor uitkomsten waar je beslissingen op baseert.

### Prior predictive check (controle vooraf)
- **Wat:** vóór het fitten laat je het model "fantaseren" wat voor omzet het verwacht met alleen de priors. Valt dat totaal buiten wat realistisch is, dan zijn de priors verkeerd.

### Posterior predictive check (controle achteraf)
- **Wat:** na het fitten vergelijk je wat het model voorspelt met de echte omzet. Lijkt het er niet op, dan mist het model iets.

---

## 4. Is het rekenwerk goed gegaan? (diagnostiek)

Deze controles zeggen of de **berekening** betrouwbaar is, niet of het model **gelijk** heeft.
Een model kan perfect berekend zijn en toch verkeerde aannames bevatten.

| Term | In gewone taal | Goed als | Wat als het fout is |
|---|---|---|---|
| **Divergenties** (divergences) | Momenten waarop het rekenwerk "uit de bocht vloog" in een lastig deel van het model | **0** | Uitkomsten zijn onbetrouwbaar; het model moet anders opgezet worden, bijvoorbeeld met strakkere priors |
| **R-hat** | Komen de 4 losse ketens op hetzelfde uit? 1,00 betekent volledig eens | **≤ 1,01** | Boven 1,05: de ketens zijn het oneens; meer rekenen of het model aanpassen |
| **ESS** (effective sample size; *bulk* en *tail*) | Hoeveel echt bruikbare, onafhankelijke trekkingen er zijn. *Bulk* gaat over het midden van de bandbreedte, *tail* over de randen | **≥ 400** per parameter | Te weinig informatie om de bandbreedte nauwkeurig te bepalen; langer rekenen |
| **MCSE** (Monte Carlo standard error) | Hoeveel het gemiddelde zou veranderen als je opnieuw rekent. De "meetfout van het rekenwerk" | **Klein ten opzichte van de bandbreedte** (bijvoorbeeld < 5% ervan) | Langer rekenen |
| **BFMI** | Kon het rekenwerk het hele model goed verkennen? | **≥ 0,2** | Het model zit lastig in elkaar; opnieuw opzetten |

Wordt in een antwoord gezegd "**diagnostiek in orde**", dan zijn al deze controles geslaagd.

---

## 5. Is het model goed? (validatie)

### Testperiode (holdout)
- **Wat:** de laatste weken (bijvoorbeeld 13) houd je achter. Het model leert zonder die weken en moet ze daarna voorspellen.
- **Waarom:** een model dat het verleden goed beschrijft maar de toekomst niet kan voorspellen, heeft het verleden "uit het hoofd geleerd".

### Time-slice cross-validation (CV, folds)
- **Wat:** hetzelfde als een testperiode, maar meerdere keren na elkaar. Train t/m maart en voorspel april–juni. Train t/m juni en voorspel juli–september. Enzovoort. Elke ronde heet een **fold**.
- **Waarom:** je ziet of het model stabiel is. Blijven de ROAS-waarden over de folds gelijk, dan zijn de conclusies robuust.

### R² (verklaarde variantie)
- **Wat:** welk deel van de schommelingen in de omzet het model verklaart. 1 is perfect, 0 is niets.
- **Let op:** een hoge R² op de trainingsdata zegt weinig. Kijk naar de R² op de **testperiode**.

### MAPE (gemiddelde procentuele afwijking)
- **Wat:** gemiddeld hoeveel procent de voorspelling naast de werkelijkheid zat. 1,5% betekent zeer nauwkeurig.

### Overfitting (overfitting)
- **Wat:** het model past te goed op het verleden en voorspelt slecht. Herken je aan een groot verschil tussen de prestaties op de trainingsdata en op de testperiode.

---

## 6. Beslissen

### Budgetoptimalisatie (budget optimization)
- **Wat:** het model berekent welke verdeling van hetzelfde budget de meeste omzet oplevert.

### Stappen in het budgetadvies (guardrail ladder)
- **Wat:** het advies wordt berekend voor kleine (±10%), middelgrote (±25%), grote (±50%) en vergaande (0–2×) verschuivingen.
- **Waarom:** kleine verschuivingen blijven dicht bij wat het model in de data heeft gezien en zijn dus betrouwbaarder. Grote verschuivingen zijn een gok buiten de ervaring van het model.

---

## 7. De modellen (frameworks)

| Naam | Van | Kort |
|---|---|---|
| **pymc-marketing** | PyMC Labs | Ons hoofdmodel, Bayesiaans, in Python |
| **Meridian** | Google | Tweede Bayesiaans model, ter vergelijking (fase 2) |
| **Robyn** | Meta | Niet-Bayesiaans (geen priors en geen echte bandbreedtes), in R (fase 3, optioneel) |

Als twee modellen hetzelfde zeggen met smalle intervallen, is dat een sterk resultaat. Zijn ze het oneens, dan kunnen de data dat kanaal niet goed onderscheiden.
