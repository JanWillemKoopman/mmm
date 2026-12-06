---
name: mmm-oorzaak-en-gevolg
description: |
  Oorzakelijke identificatie voor een MMM: waarvoor je corrigeert, waarvoor je nooit corrigeert, en waarom. Gebruik bij de keuze welke variabelen erin moeten, als de schatting van een kanaal in de opbouw fout lijkt, bij mediators (zoekvolume, sitebezoek, merkcijfers), colliders, funneleffecten of omgekeerde oorzaak, bij het bouwen van een DAG voor dag/treatment_nodes/outcome_node in pymc-marketing, of bij uitleggen waarom een MMM-coëfficiënt niet vanzelf een oorzakelijk effect is.
---

# Oorzakelijk ontwerp voor een MMM

Een MMM is een regressie die iedereen als oorzakelijke bewering behandelt. Dat mag alleen als het model
zo is opgezet dat de coëfficiënt het oorzakelijke effect *is*. De kwaliteit van de fit zegt daar niets
over: een model met R² 0,95 en de verkeerde set controls geeft een zeker maar fout antwoord, en niets
in de diagnose waarschuwt ervoor.

De vraag die een goed MMM beantwoordt, is tegenfeitelijk: *als we anders hadden uitgegeven, wat was er
dan gebeurd?* Een regressie die vraag laten beantwoorden vraagt dat je vooraf beslist waarvoor je
corrigeert, en corrigeren voor het verkeerde richt meer schade aan dan nergens voor corrigeren.

---

## 1. De vier soorten variabelen

Teken de pijlen voordat je het model schrijft.

```
CONFOUNDER            MEDIATOR                 COLLIDER              INSTRUMENT
   Z                  X -> M -> Y             X -> C <- Y            Z -> X -> Y
  / \                                                                (Z ⊥ Y | X)
 X   Y
```

| Soort | Definitie | Actie | Gevolg als je het fout doet |
|---|---|---|---|
| **Confounder** | Veroorzaakt zowel de spend als de target | **Corrigeer ervoor** | Weggelaten → het effect van de confounder gaat naar media |
| **Mediator** | Wordt door spend veroorzaakt en veroorzaakt de target | **NIET corrigeren** (tenzij je alleen het directe effect wilt) | Gecorrigeerd → het effect van media dat erdoorheen loopt, verdwijnt |
| **Collider** | Wordt door spend en door de target veroorzaakt | **NOOIT corrigeren** | Gecorrigeerd → maakt uit het niets een schijnverband |
| **Instrument** | Beweegt de spend, maar raakt de target alleen via de spend | Gebruik het om het effect aan te wijzen | Zeldzaam in een MMM; een experiment is het bruikbare geval |

Het verschil telt: een weggelaten confounder vertekent de schatting, maar een gecorrigeerde mediator
*wist* het effect dat je probeert te meten. De tweede fout komt vaker voor en valt minder op.

---

## 2. Confounders: welke echt pijn doen

Een confounder moet zowel spend als target bewegen. In een MMM is dat een korte, voorspelbare lijst.

| Confounder | Waarom hij spend beweegt | Waarom hij de target beweegt |
|---|---|---|
| **Seizoen** | Budgetten worden in het hoogseizoen ingezet | De vraag is seizoensgebonden |
| **Prijs / actie** | Media ondersteunen acties | Prijs beweegt de verkoop direct |
| **Distributie** | Lanceringsmedia gaan mee met uitbreiding | Meer beschikbaarheid, meer verkoop |
| **Trend / merkkracht** | Budgetten groeien mee met het bedrijf | Het bedrijf groeit |
| **Concurrentie** | Budgetten reageren op concurrenten | Concurrenten pakken marktaandeel |
| **Economie** | Budgetten worden gekort in slechte tijden | De vraag daalt in slechte tijden |
| **Voorraad** | Media worden stilgezet bij uitverkocht | Je kunt niet verkopen wat je niet hebt |

**Budgetteren op verwachting is het diepste probleem.** Planners geven meer uit als ze meer vraag
verwachten. Dat maakt *verwachte vraag* een confounder, en die wordt niet waargenomen. Benaderingen
helpen (verkoop in dezelfde week vorig jaar, categorievolume, een vraagindex) maar lossen het nooit
helemaal op. Dit is de reden in de opbouw waarom een MMM experimenten nodig heeft: een experiment
maakt variatie in spend die niet door verwachting is veroorzaakt.

**Benader verwachte vraag nooit met iets dat uit de huidige target is afgeleid.** Verkoop van vorige
week, verkoop van vorig jaar of een "baselineprognose" gebouwd uit de target verklaren de target
prachtig en laten media niets over. Een bijna perfect MMM lekt bijna altijd de target naar de
verklarende kant.

---

## 3. Mediators: de fout die je effect wist

Een mediator ligt op de oorzakelijke weg van media naar de target.

```
TV -> brand awareness -> brand search -> conversions
Meta -> site visits -> conversions
Radio -> store footfall -> sales
```

Corrigeer in een conversiemodel voor brand search, en het effect van TV *via* brand search verdwijnt.
Je houdt alleen het directe effect van TV over, en dat is voor een kanaal hoog in de funnel bijna nul.
Het model meldt dan met grote zekerheid dat TV niets doet.

**Hoe je een mediator van een confounder onderscheidt:** vraag wat eerst kwam en wat wat veroorzaakt.
Zoekvolume stijgt *na* de TV-flight → mediator. De rente beweegt los van je mediaplan → confounder.
Kan marketing het bewegen, dan is het geen confounder.

**Veel voorkomende variabelen die mediators zijn, geen controls:**
websitebezoeken, app-installaties, zoekvolume op de merknaam, scores voor naamsbekendheid of
overweging, omvang van de e-maillijst, volgers op social, bezoekers in de winkel, gestarte offertes,
leads.

Een van deze aan de verklarende kant van een verkoopmodel zetten is de snelste manier om een MMM te
laten zeggen dat marketing niet werkt.

**Wat je in plaats daarvan doet:**

1. **Laat het weg.** De coëfficiënt van het kanaal vangt dan het totale effect, direct en indirect. Dit
   is meestal wat je wilt.
2. **Modelleer de funnel expliciet.** Fit media → mediator, daarna mediator + media → conversies.
   Totaal effect = direct + (effect op de mediator × effect van de mediator op de target).
   pymc-marketing 1.x ondersteunt hiervoor opbouwen die met de funnel rekening houden.
3. **Corrigeer bewust, en zeg het.** Soms is het directe effect de vraag, bijvoorbeeld wat brand
   search toevoegt *bovenop* de vraag die media hogerop maakten. Dat is een geldige analyse, zolang het
   rapport zegt dat het getal een direct effect is.

**Kringredeneringen.** Zet nooit SEM-spend in een model waarvan de target zoekvolume is: zoekvolume
drijft SEM-impressies, niet andersom. De opzet met meerdere modellen in de funnel (verkoopmodel,
zoekvolumemodel, SEM-klikmodel) bestaat om de invoer van elke stap stroomopwaarts van de uitvoer te
houden.

---

## 4. Colliders: corrigeren maakt een verband dat er niet is

Een collider wordt veroorzaakt door zowel de behandeling als de uitkomst. Erop voorwaarden scheppen
maakt een afhankelijkheid tussen twee dingen die onafhankelijk waren.

Concrete gevallen in een MMM:

* **Alleen naar converteerders kijken.** Alleen weken met veel conversies analyseren, of alleen
  gebruikers die converteerden, zet een voorwaarde op de uitkomst. Elk kanaal dat ook conversies
  veroorzaakt, lijkt nu samen te hangen met alles wat dat ook doet.
* **Filteren op "campagnes die liepen".** Loopt een campagne als er budget is *en* de vooruitzichten
  goed zijn, dan is de vlag "liep" een collider.
* **Door het platform toegeschreven conversies als control.** Die worden door de media én door de
  conversie veroorzaakt. Ervoor corrigeren is tegelijk een voorwaarde op een collider *en* op een
  mediator.
* **Elk filter na de behandeling.** Weken met uitverkocht uitsluiten, "afwijkende" weken uitsluiten,
  weken met weinig spend uitsluiten: elk zet een voorwaarde op iets dat stroomafwaarts van beide ligt.

Het kenmerk: een collider wordt *na* de behandeling gemeten. Kon een variabele niet bestaan vóór de
beslissing over de spend, wees dan achterdochtig.

---

## 5. Omgekeerde oorzaak

Spend reageert net zo vaak op verkoop als verkoop op spend:

* Budgetten worden vastgesteld als percentage van de omzet.
* Performancekanalen bieden op een doel-ROAS, dus de spend stijgt als de conversieratio stijgt.
* Media worden gestopt als een product uitverkocht raakt.
* Budgetten worden naar voren gehaald als een kwartaal slecht loopt.

Symptomen: een kanaal met een negatief gefit effect; een kanaal waarvan de correlatie met de target
het sterkst is bij een *negatieve* vertraging (spend volgt verkoop); onaannemelijk hoge schattingen voor
kanalen met automatisch bieden.

Behandeling: corrigeer voor wat de terugkoppeling drijft (omzetdoelen, voorraad, conversieratio;
voorzichtig, want sommige zijn mediators); modelleer op een detailniveau dat grover is dan de
terugkoppeling (budgetten per maand vaststellen is in maanddata niet te zien); of draai een
experiment, dat de kringloop per definitie doorbreekt.

---

## 6. De DAG opschrijven

De discipline is meer waard dan het plaatje. Pijlen opschrijven dwingt je te zeggen wat volgens jou wat
veroorzaakt, en meningsverschillen komen boven voordat het model wordt gefit in plaats van tijdens de
presentatie.

```python
dag = """
digraph {
    season -> demand;   season -> tv_spend;   season -> search_spend;
    price -> sales;     price -> promo_spend;
    distribution -> sales;
    tv_spend -> brand_search;   brand_search -> sales;   tv_spend -> sales;
    search_spend -> sales;
    demand -> sales;    demand -> search_spend;
}
"""
mmm = MMM(
    ..., dag=dag,
    treatment_nodes=["tv_spend", "search_spend", "promo_spend"],
    outcome_node="sales",
)
```

pymc-marketing gebruikt de DAG om een geldige set correcties te vinden (vereist de extra `dag`:
`dowhy`, `networkx`, `pygraphviz`). `pymc_marketing.mmm.causal` biedt ook `BuildModelFromDAG`,
`CausalGraphModel` en `TBFPC`: een routine voor oorzakelijke ontdekking met Bayes-factoren, gericht op
een targetvariabele. Behandel wat die vindt als hypothese om met het marketingteam over te
discussiëren, nooit als opzet om over te nemen.

**Een minimale werkwijze voor een DAG in een intake-workshop:**

1. Noem elke variabele, ook de niet gemeten (schrijf "verwachte vraag" op, ook al kun je die niet
   waarnemen).
2. Vraag voor elk paar: kan A B veroorzaken? Kan B A veroorzaken? Kan iets beide veroorzaken?
3. Markeer over welke pijlen het marketingteam het oneens is: dat zijn de aannames die het rapport moet
   noemen.
4. Lees de set correcties af. Alles stroomafwaarts van een behandeling hoort er niet in.

---

## 7. Van coëfficiënt naar oorzakelijke bewering

Een mediacoëfficiënt is alleen een oorzakelijk effect als dit allemaal klopt:

- [ ] Elke confounder is gemeten en zit in het model (prijs, distributie, seizoen, concurrentie,
      economie).
- [ ] Er wordt voor geen enkele mediator gecorrigeerd (geen sitebezoeken, brand search of
      naamsbekendheid aan de verklarende kant).
- [ ] Er is geen voorwaarde op een collider gezet, en er is niet gefilterd na de behandeling.
- [ ] De variatie in spend komt niet alleen door de vraag (er is flighting, verschil tussen regio's,
      of een experiment).
- [ ] Het kanaal is aan te wijzen: de spend varieert echt, en valt niet samen met een ander kanaal.
- [ ] De vorm van het model kan de echte respons uitdrukken (carryover lang genoeg, vorm van de
      saturation aannemelijk).
- [ ] De schatting klopt met een experiment, of is ermee gekalibreerd.

Elk niet aangevinkt vakje is een voorbehoud dat in het rapport hoort. Twee of drie niet aangevinkt, en
de juiste uitvoer is een bandbreedte met een advies om te testen, geen puntschatting met een
geadviseerd budget.

---

## 8. Een uitkomst onderzoeken die in de opbouw fout is

| Symptoom | Oorzakelijke oorzaak | Oplossing |
|---|---|---|
| Brand search heeft de hoogste ROAS | Mediatoreffect: het oogst vraag die media hogerop maakten | Modelleer de funnel, corrigeer voor de vraag, of draai een brand-search-holdout |
| TV laat geen effect zien | De mediator ervan (brand search, sitebezoek) zit als control in het model | Haal de mediator weg, of bereken het totale effect erdoorheen |
| Een kanaal is negatief | Omgekeerde oorzaak, of spend gedateerd op factuur in plaats van levering | Controleer eerst de datering van de data; zoek daarna de terugkoppeling |
| Media verklaren >60% van de verkoop | Ontbrekende confounder, meestal prijs of distributie | Voeg de factor toe |
| Elk kanaal ziet er geweldig uit | Seizoen of trend zonder control, en alles hangt ermee samen | Controleer het aandeel van de baseline en de seizoensterm |
| Retargeting verslaat prospecting | Selectie op mensen die toch al zouden converteren | Holdout-test; verwacht dat het model het hier mis heeft |
| Uitkomsten schommelen tussen verversingen | Het model kan het antwoord niet aanwijzen; kleine wijzigingen verschuiven een verdeling op het scherpst van de snede | Voeg samenhangende kanalen samen, scherp priors aan, kalibreer |

---

## 9. Wat de frameworks je geven

| | pymc-marketing | Meridian | Robyn |
|---|---|---|---|
| Correctie op basis van een DAG | `dag`, `treatment_nodes`, `outcome_node` (dowhy) | nee | nee |
| Oorzakelijke ontdekking | `causal.TBFPC` | nee | nee |
| Funnel / mediatie | opbouwen die met de funnel rekening houden | niet ingebouwd | nee |
| Aparte niet-media-behandelingen | via `control_columns` + strikte rolindeling | plek `non_media_treatments` | `context_vars` + `context_signs` |
| Experiment als likelihood | `add_lift_test_measurements` | ROI-priors (`roi_calibration_period`) | `calibration_input` (derde doel) |
| Tekenvoorwaarden | bereik van de prior | soort prior | `paid_media_signs`, `context_signs` |

Geen van hen controleert je oorzakelijke aannames. Ze geven je de woorden om ze uit te drukken; ze goed
uitdrukken is jouw werk.

---

## Verwante skills

`mmm-kanaaltypen` voor welke variabelen van nature mediators zijn;
`mmm-basislijn-en-trend` voor confounders die in de baseline zitten;
`mmm-testen-en-kalibreren` om op te lossen wat waarneming niet kan;
`mmm-validatie` voor weerleggingstests die deze aannames onderzoeken.
