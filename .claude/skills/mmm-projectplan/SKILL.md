---
name: mmm-projectplan
description: |
  Een MMM-traject van begin tot eind plannen en uitvoeren: afbakening, afstemming met stakeholders, werkwijze per fase, doorlooptijden, poorten, op te leveren stukken, ververstempo en veelvoorkomende valkuilen. Gebruik bij de start van een nieuw MMM-project, het schrijven van een projectplan of voorstel, de vraag wat er nu moet gebeuren, het inschatten van de inspanning, het vastleggen wanneer een fase "klaar" is, of het opzetten van een vaste meetpraktijk.
---

# Een MMM-traject plannen

Een MMM-project mislukt veel vaker om organisatorische dan om statistische redenen: de verkeerde
vraag, data die in week zes binnenkomt, een stakeholder die het antwoord toch nooit zou accepteren, of
een model dat wordt opgeleverd zonder dat iemand heeft besloten waarvoor het zou worden gebruikt.

Dit is de werkwijze, de poorten, en wat je zegt als een fase nog niet kan worden afgesloten.

---

## 0. Eerst: is een MMM het juiste instrument?

| Vraag | Juiste instrument |
|---|---|
| Hoe verdelen we het budget van volgend jaar over de kanalen? | **MMM** |
| Werkte deze ene campagne? | Experiment / lift test |
| Welke creatie werkt beter? | A/B-test |
| Op welke gebruikers moeten we richten? | Attributie / uplift-modellen |
| Wat wordt de verkoop volgend kwartaal? | Prognosemodel |
| Levert dit kanaal überhaupt iets extra op? | **Experiment**, daarna een MMM om het breder te trekken |

Een MMM beantwoordt *de verdeling over kanalen in de tijd*. Het is slecht in tactiek binnen een
kanaal, slecht in korte termijnen, en slecht in alles wat op het niveau van gebruikers moet.

**Minimale haalbaarheid:** ≥ 2 jaar historie (of een geo-panel dat dat vervangt); echte variatie in
spend; target en spend door de hele periode op dezelfde manier gemeten; en minstens één stakeholder
die op de uitkomst gaat handelen.

Heeft iemand over drie weken een antwoord nodig en bestaat de data niet, zeg dat dan in week één.

---

## 1. Fases

### Fase 1: afbakenen en afstemmen (week 1)

**Doe:** spreek af welke beslissing het model gaat ondersteunen; spreek de target af; maak een lijst
van de kanalen en hun rol; bepaal wie de uitkomst moet geloven; haal bestaande overtuigingen boven
("iedereen weet dat TV werkt"), want daar gaat het model tegenaan botsen.

**Oplevering:** een afbakening van één pagina: beslissing, target, kanalen, gebied, detailniveau,
planning, en wat uitdrukkelijk buiten de opdracht valt.

**Poort:** een benoemde beslisser heeft de target schriftelijk goedgekeurd. De target later
veranderen maakt alles erna ongeldig, en dat gebeurt vaker dan zou moeten.

**Waarschuwingsteken:** niemand kan zeggen wat hij anders zou doen afhankelijk van het antwoord.

### Fase 2: data verzamelen (week 2–5; het langste traject)

**Doe:** verzamel exports van platforms, werkelijke cijfers van finance, verkoop, prijs, distributie,
concurrentie- en macrodata; bouw de indeling van campagnes naar kanalen; zet datums op *levering*;
stem spend af met finance.

**Oplevering:** een modeldataset plus een auditrapport van de data.

**Poort:** de audit heeft geen blokkerende fouten, en bij elke waarschuwing is een besluit
vastgelegd.

```bash
/mmm-intakegesprek            # capture the spec
/mmm-data-analyseren      # run the audit
```

**Realiteit:** deze fase duurt altijd langer dan gepland. Vraag de data in week 1 aan, tegelijk met
het afbakenen. De meest voorkomende verrassing in week 6 is dat TV-spend alleen per maand bestaat.

### Fase 3: de opzet (week 5–6)

**Doe:** teken de DAG (het oorzakenschema); geef elke kolom een rol (paid / RF / organisch /
niet-media-behandeling / control); kies detailniveau en gebied; zet priors vanuit de kanaalindeling en
bestaande experimenten; kies de opzet van de baseline bewust.

**Oplevering:** een volledige spec plus een auditrapport van de priors dat elke prior uitlegt.

**Poort:** de prior predictive check slaagt: het daaruit volgende media-aandeel is aannemelijk en de
band dekt het waargenomen bereik zonder tien keer te breed te zijn.

```bash
/mmm-stuurvariabelen-voorstellen
/mmm-priors-voorstellen
/mmm-model-bouwen
```

**Dit is de fase die mensen overslaan.** In de opzet wordt beslist of het oorzakelijk klopt; alles
daarna is schatten.

### Fase 4: fitten en controleren (week 6–7)

**Doe:** fit; controleer de convergence; controleer de baseline *voordat* je naar een ROAS kijkt; draai
cross-validation; draai weerleggingstests.

**Oplevering:** een gefit model plus een diagnoserapport.

**Poort:** r-hat ≤ 1,01, geen divergences, baseline nooit negatief, CV-gat < 0,20, geen kanaal met
een onaannemelijk aandeel.

```bash
/mmm-model-doorrekenen
/mmm-model-controleren
```

**Ga niet verder met interpreteren als een model hierop faalt.** Een negatieve baseline of chains die
niet zijn geconvergeerd betekenen dat er geen uitkomsten zijn om te interpreteren.

### Fase 5: verbeteren (week 7–9)

**Doe:** draai een toernooi over varianten van de opbouw; test de gevoeligheid voor de opzet van de
baseline; voeg kanalen samen die de data niet kan scheiden; kalibreer met eventuele experimenten.

**Oplevering:** een leaderboard en een gekozen model met de redenering erbij.

**Poort:** de conclusies blijven staan bij redelijke andere opzetten, of de instabiliteit is
vastgelegd als bandbreedte.

```bash
/mmm-model-verbeteren
```

**Scoor op voorspellen buiten de trainingsdata en op stabiliteit, niet op fit.** Een toernooi dat op
R² scoort, kiest het model dat het best uit het hoofd leert.

### Fase 6: interpreteren en rapporteren (week 9–10)

**Doe:** bouw het verhaal van de decompositie; bereken ROAS/CPA met intervallen via tegenfeitelijke
incrementaliteit; draai budgetscenario's; schrijf voor elke doelgroep.

**Oplevering:** rapporten voor CMO, CFO, Marketing Ops en Data Science.

**Poort:** het advies staat er als bandbreedte met een genoemde zekerheid, en de voorbehouden staan in
het deck en niet in een voetnoot.

```bash
/mmm-rapporten
```

### Fase 7: in gebruik nemen en meten (doorlopend)

**Doe:** spreek af wat er echt verandert; richt de verandering zo in dat het effect meetbaar is; plan
de experimenten die de onzekerheid het meest verkleinen; zet een ververstempo vast.

**Oplevering:** een plan voor ingebruikname en een roadmap voor metingen.

**Poort:** minstens één budgetbeslissing is genomen en één experiment ingepland.

**Een MMM dat niets verandert, was een dure manier om priors te bevestigen.**

---

## 2. Doorlooptijd

| Situatie | Realistisch |
|---|---|
| Schone data al verzameld, landelijk | 3–4 weken |
| Gebruikelijk eerste MMM, landelijk | 8–12 weken |
| Eerste MMM, geo-panel, meerdere markten | 12–16 weken |
| Kwartaalverversing van een bestaand model | 1–2 weken |

Ruwweg 60% van de doorlooptijd gaat naar data. Elk plan dat daar minder voor reserveert, is een plan
om de dataproblemen laat te ontdekken.

---

## 3. Verdeling van de inspanning, en waar die heen hoort

| Activiteit | Gebruikelijk | Beter |
|---|---|---|
| Data verzamelen en opschonen | 50% | 45% |
| Opzet en oorzakelijk ontwerp | 5% | **20%** |
| Fitten en afstellen | 25% | 10% |
| Validatie | 5% | **15%** |
| Rapporteren en in gebruik nemen | 15% | 10% |

De meest voorkomende misverdeling: uren in het afstellen van de sampler en modelvarianten die beter in
de set controls hadden kunnen gaan. Problemen met convergence zijn meestal problemen met de opzet in
een andere vermomming.

---

## 4. Omgaan met stakeholders

| Stakeholder | Wil | Vreest | Geef hem |
|---|---|---|---|
| CMO | Een verdedigbaar verhaal | Horen dat merk niet werkt | Bijdrage in gewone taal, marges, een expliciete noot over effecten op lange termijn |
| CFO | Efficiëntie en verantwoording | Getallen die hij niet kan controleren | Spend tegenover opbrengst met intervallen, open werkwijze, aansluiting op finance |
| Kanaalverantwoordelijken | Een eerlijke behandeling van hun kanaal | Gekort worden op een getal dat ze wantrouwen | Positie op de saturation-curve per kanaal, en wat de schatting zou veranderen |
| Data science | Een model dat overeind blijft | Een black box krijgen | Volledige diagnose, opzet, code en bekende beperkingen |

**Vang de botsing vroeg op.** Zal het model waarschijnlijk zeggen dat brand search te veel eer krijgt,
zeg dat dan in week twee en leg uit waarom, zodat de bevinding verwacht binnenkomt en niet als
aanval. Een goed MMM sneuvelt het vaakst doordat het bij zijn eerste verschijning een verrassing is
voor degene van wie het budget ter discussie staat.

**Twee dingen die je belooft en waarmaakt:** elk getal komt met een marge, en elk voorbehoud staat in
het deck.

---

## 5. Ververstempo

| Tempo | Past bij | Let op |
|---|---|---|
| Per kwartaal | De meeste bedrijven | Instabiliteit tussen verversingen = een model dat het antwoord niet kan aanwijzen |
| Per maand | Snel bewegend, hoge spend | Overreageren op ruis; mediaplannen draaien niet zo snel |
| Per jaar | Stabiele, trage categorieën | Structurele veranderingen die ongemerkt optellen |

Bij elke verversing: draai de audit opnieuw (nieuwe data brengt nieuwe gaten en nieuwe campagnes);
vergelijk de conclusies met de vorige run en verklaar elke grote verschuiving; neem nieuwe
experimenten mee; controleer of de kanaalindeling nog past bij hoe media worden ingekocht.

**Grote schommelingen op 13 weken nieuwe data betekenen dat het model het antwoord niet kan
aanwijzen**, niet dat de wereld veranderde. Zoek het uit voordat je publiceert.

---

## 6. Valkuilen

| Valkuil | Voorkomen |
|---|---|
| Target halverwege veranderd | Laat hem in fase 1 goedkeuren |
| Data komt in week 6 binnen | Vraag in week 1 aan; escaleer volgens planning |
| Model zegt dat een favoriet kanaal inefficiënt is, en wordt afgewezen | Noem de mogelijkheid vroeg; kom met een experiment, niet alleen met een model |
| Uitkomsten schommelen tussen verversingen | Voeg samenhangende kanalen samen; scherp priors aan; kalibreer |
| Prachtig model, er verandert niets | Spreek het plan voor ingebruikname af vóór de presentatie |
| Media verklaren 90% van de verkoop | De baseline is uitgehongerd: ontbrekende prijs, distributie of trend |
| Iedereen discussieert over de methode | Spreek de validatiecriteria af in fase 1, voordat iemand uitkomsten ziet |
| Model wordt onbeheersbaar | Pijplijn met versies, kanaalindeling met versies, runs met vingerafdruk |

---

## 7. Vragen voor de eerste dag

**Beslissing.** Wat doe je anders afhankelijk van het antwoord? Wie keurt het goed? Wanneer wordt
het budget vastgesteld?

**Target.** Omzet, conversies, of iets anders? Welk systeem is de bron van waarheid? Is de definitie
binnen de modelperiode veranderd?

**Kanalen.** Wat wordt er ingekocht? Door wie? Is de spend beschikbaar op het detailniveau en de
timing van de levering? Welke kanalen staan altijd aan?

**Confounders.** Beweegt de prijs? De distributie? Is er iets structureels veranderd: een
herlancering, een pandemie, een wissel van tracking, een concurrent die verdween?

**Experimenten.** Is er ooit iets getest? Kunnen we tijdens het project een test draaien?

**Gebied.** Is er data per regio? Kunnen media per regio worden ingezet?

**Historie.** Hoeveel periodes? Bekende breuken? Een eerder MMM, en wat zei dat?

**Politiek.** Wie zal het oneens zijn met het antwoord, en wat zou hem van mening doen veranderen?

---

## 8. Wanneer is het klaar

Een MMM-traject is af als:

- [ ] Het model convergeert en door zijn diagnose komt.
- [ ] De baseline aannemelijk is en nooit negatief.
- [ ] De conclusies overeind blijven bij redelijke andere opzetten, of de bandbreedte wordt gemeld.
- [ ] Minstens één kanaal met een experiment is gekalibreerd, of het ontbreken daarvan als
      belangrijkste beperking wordt genoemd.
- [ ] Elke stakeholder een rapport heeft op het juiste niveau.
- [ ] Er een budgetbeslissing is genomen, of die met een reden uitdrukkelijk is uitgesteld.
- [ ] Het volgende experiment is ingepland.
- [ ] Iemand anders de pijplijn kan herhalen uit de spec en de data met vingerafdruk.

---

## Verwante skills

`mmm-intakevragen` voor de spec; `mmm-dataset-bouwen` voor fase 2;
`mmm-oorzaak-en-gevolg` en `mmm-kanaaltypen` voor fase 3; `mmm-modelcontrole` en
`mmm-validatie` voor fase 4–5; `mmm-rapporteren` voor fase 6;
`mmm-testen-en-kalibreren` voor fase 7.
