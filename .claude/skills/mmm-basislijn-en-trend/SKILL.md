---
name: mmm-basislijn-en-trend
description: |
  De baseline van een MMM (intercept, trend, seizoen en controls) en hoe die met media strijdt om dezelfde variatie. Gebruik als de baseline negatief, onaannemelijk groot of klein is, bij de keuze tussen een vaste intercept, een lineaire trend, changepoints, knots of een intercept die in de tijd varieert, als het seizoen het effect van media opslokt, bij het laten kloppen van de decompositie, of bij uitleggen aan een stakeholder "wat er toch wel was gebeurd".
---

# Baseline en trend: het deel van het model dat niemand controleert

Elk MMM beantwoordt één vraag, *wat was er toch wel gebeurd?*, en al het andere is rekenwerk op wat
overblijft. De baseline is dat antwoord. Bijna elke onaannemelijke ROAS in een af model is een
baselineprobleem dat de naam van een kanaal draagt.

Een MMM deelt de target zo op:

```
target = baseline + media + noise
baseline = intercept + trend + seasonality + controls + non-media treatments
```

(Target = baseline + media + ruis; baseline = intercept + trend + seizoen + controls +
niet-media-behandelingen.)

De baseline en media strijden om precies dezelfde variatie. Alles wat je de baseline laat opslokken,
is niet meer beschikbaar voor media, en alles wat je uit de baseline weglaat, wordt toegeschreven aan
het kanaal dat toevallig tegelijk bewoog. Er bestaat hier geen neutrale keuze; elke opzet van de
baseline is een prior over hoeveel marketing doet.

---

## 1. Controleer altijd eerst de baseline

Voordat je één ROAS leest:

| Controle | Gezond | Wat een fout betekent |
|---|---|---|
| Baseline nooit negatief | 0 negatieve periodes | Het model beweert dat het bedrijf zonder marketing minder dan niets zou verkopen. In de opbouw kapot. |
| Aandeel baseline in de target | ~50–90% voor een gevestigd merk | Onder 30%: media krijgen de eer van het bedrijf. Boven 95%: er is geen ruimte meer voor media. |
| Verloop van de baseline begin→eind | binnen ±50% | Groot onverklaard verloop betekent een ontbrekende structurele factor, en maakt elk advies voor de toekomst wankel. |
| Vorm van de baseline | glad, of stappen die je kunt benoemen | Golfjes die het flightingpatroon van campagnes volgen, betekenen dat de baseline media opeet. |
| Grootte van het seizoen | klopt met het bekende seizoen | Een onaannemelijk grote seizoensterm slokt seizoenscampagnes op. |

```python
from mmm_ai.diagnostics import decompose, check_baseline
dec = decompose(mmm.idata)          # totals and shares in target units
print(dec["shares"])                # intercept / trend / seasonality / controls / media
print(check_baseline(mmm.idata, decomposition=dec))
```

In Meridian: `analyzer.baseline_summary_metrics()` en
`analyzer.negative_baseline_probability()`; die laatste bestaat juist omdat deze fout vaak genoeg
voorkomt om een eigen controle te verdienen.

---

## 2. Negatieve baseline

**Wat het betekent.** Het gefitte verloop van intercept plus controls zakt in sommige periodes onder
nul. Omdat de target niet negatief kan zijn, moeten de bijdragen van media het verschil goedmaken: het
model leent van een onmogelijk tegenfeitelijk scenario om media te betalen.

**Gevolgen.** De bijdrage van elk kanaal is opgeblazen met wat de baseline tekortkwam. ROAS, aandelen
in de bijdrage en de budgetoptimizer komen hier allemaal uit voort, dus geen ervan is bruikbaar.

**Oorzaken, in de volgorde waarin je ze controleert:**

1. **Een ontbrekende trend.** Het bedrijf groeide of kromp en het model heeft alleen een constante
   intercept. Media die ook groeiden, nemen de trend op, en de intercept wordt omlaag gedrukt om dat te
   compenseren.
2. **Een ontbrekende structurele factor.** De distributie groeide, een concurrent vertrok, de prijs
   veranderde, er was een pandemie.
3. **Een te flexibel seizoen.** Veel Fourier-termen kunnen tussen de pieken ver onder nul zwaaien.
4. **Een control zonder beperking met een grote negatieve coëfficiënt.**
5. **Priors die media te hoog dwingen.** Een kalibratievoorwaarde of een sterke ROI-prior kan de
   mediaterm groter maken dan de data steunt, en de intercept vangt het restant op.

**Oplossingen.** Voeg de ontbrekende factor toe. Bestaat die niet, voeg dan een trend toe (zie §3),
maar besef dat een trend een erkenning is dat er iets echts ontbreekt, geen verklaring. Sommigen
dwingen de baseline niet-negatief met een link-functie of een prior op de intercept die alleen
positieve waarden toelaat; dat haalt het symptoom weg zonder de oorzaak, en hoort een laatste redmiddel
te zijn met een noot in het rapport.

---

## 3. Een trend kiezen

| Optie | Wat het zegt | Prijs |
|---|---|---|
| **Geen trend** | Het niveau van het bedrijf is constant | Elk echt verloop wordt aan media toegeschreven |
| **Lineaire term** | Gestage groei of daling | Kan niet buigen; extrapoleert slecht |
| **`LinearTrend(n_changepoints=k)`** | Stuksgewijs lineair, buigt op k punten | k parameters meer; changepoints bij campagnewissels stelen het signaal van media |
| **Knots (Meridian)** | Stuksgewijs lineaire tijdseffecten op gekozen knots | `knots=None` op een geo-model betekent *één knot per periode*: een baseline die alles kan fitten |
| **`time_varying_intercept=True` (HSGP)** | Een vloeiend variërende baseline | Heel flexibel; heeft 104+ periodes nodig, en de keuze van de lengthscale is een modelkeuze, geen standaard |

**Deze afweging is het hele spel.** Een flexibele baseline verklaart de data beter en wijst minder aan
media toe. Een starre baseline wijst meer aan media toe, ook dingen die media niet deden. Geen van
beide is "juist": de opzet legt vast hoeveel van de variatie je aan marketing toeschrijft.

Praktisch:

* **Verklaar** het verloop liever dan het **op te slokken**. Een distributievariabele is meer waard
  dan welke trendterm ook, omdat het een factor is waar je op kunt handelen, en een trend niet.
* Maak de flexibiliteit **grover dan het flightingpatroon van je media**. Wisselen campagnes per
  maand, dan slokt een baseline die per maand kan buigen ze op. Lengthscales van een kwartaal of meer
  (`ls_mu` ≈ 13 weken) houden de twee uit elkaar.
* Laat in Meridian **`knots=None` op een geo-model nooit staan** zonder het bewust te kiezen. Dat geeft
  één coëfficiënt per periode, de flexibelste baseline die er is. Kies een expliciet aantal, of
  `enable_aks=True` om de automatische keuze van knots te laten beslissen.
* **Test de gevoeligheid.** Fit met en zonder de flexibele baseline en vergelijk het media-aandeel.
  Beweegt dat een derde, dan stuurt de opzet van de trend je conclusie en niet de data, en dat moet in
  het rapport staan.

### Merkeffecten op lange termijn

Een intercept die in de tijd varieert, is ook hoe merkopbouw zichtbaar wordt: langdurige investering
hoog in de funnel tilt het basisniveau op in plaats van pieken per week te geven. Een starre baseline
geeft merkmedia dus te *weinig* eer, en een flexibele slokt het helemaal op. Geen van beide uitersten
klopt, en geen model op alleen waarnemingen lost het op. Gaat de vraag over effecten op lange termijn,
dan heb je een langere reeks nodig (3+ jaar), een variabele uit merkonderzoek, of een expliciete
opbouw in twee stappen; geen betere trendterm.

---

## 4. Seizoen

**Fourier-termen** vangen een gladde jaarvorm. `yearly_seasonality=n` voegt `2n` parameters toe. Meer
termen passen scherpere vormen en slokken meer variatie op.

* Weekdata: 4–8 termen is meestal goed. Begin bij 4.
* Sterk, piekerig seizoen: verhoog **niet** gewoon de orde. Fourier-termen passen scherpe pieken door
  te golven, wat rimpelingen aan weerszijden van de piek geeft en de baseline negatief kan duwen.
* Heel zwak seizoen: 2–4 termen, of geen. Extra termen fitten ruis.

**Benoemde gebeurtenissen** (kerst, Black Friday, ramadan, Golden Week, terug naar school,
belastingdeadlines) horen expliciete 0/1-indicatoren te zijn, niet aan Fourier overgelaten. Het zijn
sprongen, en precies dan lopen campagnes. Zonder vlag geeft het model de verkoop van Black Friday aan de
media die tijdens Black Friday liepen.

**Dagdata** heeft daarnaast termen per weekdag nodig (`WeeklyFourier`), en in sommige categorieën
betaaldagen of effecten aan het eind van de maand.

```python
from mmm_ai.data_prep import add_calendar_features, add_event_flags
df = add_calendar_features(df, "date", country="GB")
df = add_event_flags(df, "date", {"black_friday_2024": ("2024-11-25", "2024-12-02")})
```

**De controle**: is het seizoen sterk *en* lopen campagnes met het seizoen mee, dan zijn seizoen en
media deels verstrengeld. Controleer de correlatie tussen de spend van elk kanaal en het gefitte
seizoensdeel. Waar die hoog is, bepalen je priors de verdeling, en alleen een experiment tijdens het
seizoen kan het beslechten.

---

## 5. Controls: wat in de baseline hoort

Een control verdient zijn plek als hij (a) de target beweegt en (b) samenhangt met media. Iets dat op
(a) faalt, voegt ruis toe; iets dat op (b) faalt, kan geen kwaad maar is nutteloos.

| Categorie | Voorbeelden | Waarom het telt |
|---|---|---|
| Prijs | prijsindex, kortingsdiepte, actievlag | Samen met media gepland. **Wordt het vaakst vergeten.** |
| Distributie | ACV, aantal winkels, voorraad | Beweegt de verkoop los van media; hangt samen met lanceringsmedia |
| Concurrentie | spend van concurrenten, share of voice, acties van concurrenten | Reactie op concurrentie lijkt op slijtage van media |
| Macro | consumentenvertrouwen, werkloosheid, categorievolume, rente | Beweegt traag; kan samenvallen met de trend |
| Operationeel | levertijden, storingen op de site, capaciteit van het callcenter | Verklaart dalingen die media de schuld krijgen |
| Kalender | feestdagen, evenementen, boekhoudperiodes | Scherp, en vlak naast campagnes |
| Weer | temperatuur, afwijking in neerslag | Groot bij eten, drinken, kleding, tuin, doe-het-zelf |

Twee waarschuwingen:

* **Controls worden niet geschaald** door pymc-marketing (target en kanalen wel). Een control op een
  heel andere schaal laat de standaardprior `gamma_control` iets betekenen wat je niet bedoelde.
  Standaardiseer controls zelf.
* **Neem geen mediator op als control.** Een variabele die marketing *veroorzaakt*
  (websitebezoeken, zoekvolume op de merknaam, app-installaties) slokt het effect van marketing op als
  je hem als control opneemt. Dat is geen correctie, het is wissen. Zie de skill over oorzakelijk
  ontwerp.

---

## 6. De decompositie laten kloppen

De onderdelen moeten de gefitte target weer opbouwen. Bij een identity-link tellen ze precies op:

```
intercept + trend + seasonality + controls + media == fitted target
```

Twee dingen verbreken dit terecht:

* **Log-link.** Onderdelen combineren vermenigvuldigend, dus tegenfeitelijke bijdragen per onderdeel
  tellen op tot *meer* dan het totaal: wisselwerkingen worden geteld door elk onderdeel dat meedoet.
  Gebruik `compute_counterfactual_contributions_dataset()` en zeg dat in het rapport.
* **Genormaliseerde schaal.** `channel_contribution` in de posterior staat in eenheden geschaald op het
  maximum. Vermenigvuldig met `target_scale` voordat je met iets echts vergelijkt. Een intercept die
  constant is in de tijd heeft geen `date`-dimensie en moet over de periodes worden uitgespreid
  voordat je optelt. Vergeet je dat, dan schat je de baseline een factor *aantal periodes* te laag, en
  zo "laat" een model zien dat media 90% van de verkoop maken.

`mmm_ai.diagnostics.decompose()` regelt beide en is de ene bron die de controles van baseline en
toewijzing delen, zodat ze geen tegenstrijdige aandelen kunnen melden.

---

## 7. De baseline uitleggen aan stakeholders

De baseline is het meest onbegrepen getal in het deck. Twee manieren die werken:

* *"Als we alle gemeten marketing uitzetten en al het andere hetzelfde blijft, schat het model dat
  het bedrijf nog ongeveer 70% van de huidige verkoop zou halen. Dat is merkkracht, distributie,
  herhaalaankopen en vraag die we dit kwartaal niet hebben gemaakt."*
* *"De baseline is geen 'gratis' verkoop. Het is het opgebouwde resultaat van alles wat we eerder
  deden, plus alles buiten marketing. Hij staat ook niet vast: stopt de merkinvestering, dan brokkelt
  hij af over een periode die langer is dan dit model kan zien."*

Vermijd: de baseline "organisch" noemen, alsof hij gratis en blijvend is. Hij is geen van beide, en hem
als bodem behandelen is hoe merkbudgetten worden gekort.

---

## 8. Checklist voor de diagnose

```
Baseline negative anywhere?
  -> Add the missing driver (distribution, price, competitor, regime change)
  -> Failing that, add a trend and note the assumption
  -> Reduce Fourier order if the negative periods sit between seasonal peaks

Baseline < 30% of target?
  -> An omitted driver is being credited to media. Which one moves with the media plan?
  -> Check the intercept prior: centred near 1.0 in scaled space starves media,
     centred near 0 starves the baseline

Baseline > 95% of target?
  -> Too-flexible trend or seasonality. Coarsen it and refit
  -> Or media genuinely does very little; an experiment will tell you which

Baseline tracks campaign flighting?
  -> The trend is absorbing media. Coarsen the lengthscale / reduce changepoints

Baseline drifts > 50% with no explanation?
  -> A structural variable is missing. Forecasts from this model are not trustworthy

Media share moves a lot when the trend spec changes?
  -> Your conclusion is a modelling choice. Report the range, not a point,
     and prioritise an experiment
```

Kort: negatief → voeg de ontbrekende factor toe, anders een trend. Onder 30% → een weggelaten factor
krijgt de eer van media. Boven 95% → trend of seizoen te flexibel. Volgt de campagnes → maak de trend
grover. Groot onverklaard verloop → er ontbreekt een structurele variabele. Beweegt het media-aandeel
sterk met de trendopzet → meld een bandbreedte en geef een experiment voorrang.

---

## Verwante skills

`mmm-oorzaak-en-gevolg` voor mediators en controls; `mmm-kanaaltypen` voor wat in de baseline hoort en
wat in media; `mmm-modelcontrole` voor de automatische controles; `mmm-testen-en-kalibreren` voor een
verdeling tussen baseline en media die de data niet kan beslechten.
