---
name: mmm-validatie
description: |
  Toetsen of een MMM te vertrouwen is, en niet alleen goed fit: cross-validation voor tijdreeksen, holdouts, weerleggingstests, parameters terugvinden op gesimuleerde data, stabiliteit tussen verversingen, en gevoeligheid voor de opzet. Gebruik bij de vraag of een model goed genoeg is voor budgetbeslissingen, bij het ontwerpen van een validatieplan, bij placebo- of deelverzameling-tests, bij de vraag of conclusies overeind blijven bij redelijke andere opzetten, of bij uitleggen waarom R² geen validatie is.
---

# Een MMM valideren

Een goede fit is geen validatie. Een model met R² 0,95 kan het over elk kanaal mis hebben, omdat de
beslissende parameters van een MMM (de verdeling van de eer tussen samenhangende kanalen, de grens
tussen baseline en media, de vorm van de saturation-curve buiten de waargenomen spend) maar zwak door
de fit worden vastgelegd. Twee modellen die even goed voorspellen, kunnen een tegenovergesteld budget
adviseren.

Validatie stelt een andere vraag: **zou het advies van dit model nog kloppen als de wereld een beetje
anders was dan de steekproef die we toevallig zagen?**

---

## 1. Vijf niveaus, van zwak naar sterk

| Niveau | Wat het toetst | Wat het je niet kan vertellen |
|---|---|---|
| 1. Fit op de trainingsdata | Kan het model zijn trainingsdata nabootsen | Niets over nieuwe data of oorzaken |
| 2. Voorspellen op nieuwe data | Voorspelt het periodes die het niet kende | Of de *decompositie* klopt: een model kan goed voorspellen met een foute toewijzing |
| 3. Stabiliteit | Blijven conclusies overeind bij herbemonsteren, verversen en redelijke andere opzetten | Of ze kloppen, alleen of ze stabiel zijn |
| 4. Weerlegging | Faalt het netjes op tests waarop het hoort te falen | Of de overgebleven schatting de ware is |
| 5. Experiment | Klopt de schatting met een gerandomiseerde meting | Alleen voor het geteste kanaal, spendniveau en periode |

Niveau 1–2 is het minimum. **Op niveau 3 zouden de meeste beoordelingen van een MMM hun tijd moeten
steken, en dat doen ze meestal niet.** Niveau 5 is het enige dat oorzakelijkheid aantoont; daarom
bestaat de skill over experimenten.

---

## 2. Cross-validation voor tijdreeksen

Willekeurige k-fold is hier ongeldig: die traint op de toekomst om het verleden te voorspellen, en
adstock lekt over de grenzen van de folds. Gebruik plakken met een groeiend venster.

```python
from pymc_marketing.mmm import TimeSliceCrossValidator

cv = TimeSliceCrossValidator(
    n_init=80, forecast_horizon=13, step_size=13, date_column="date",
    sampler_config={"draws": 1000, "tune": 1500, "chains": 4, "target_accept": 0.95},
)
class Builder:
    def build_model(self, X, y): return make_mmm()
combined = cv.run(X, y, mmm=Builder())
```

```
Fold 1: train[0:80]   test[80:93]
Fold 2: train[0:93]   test[93:106]
Fold 3: train[0:106]  test[106:119]
```

Lees drie dingen, niet één:

* **Niveau.** Een CV-R² boven ~0,6 is een redelijke lat voor weekdata.
* **Het gat.** `in_sample_R² − CV_R²` boven 0,20 betekent uit het hoofd leren. Scherp priors aan,
  verlaag de Fourier-orde, voeg samenhangende kanalen samen.
* **Stabiliteit van de parameters over de folds** (`mmm.plot.param_stability()`). Dit deel wordt
  overgeslagen en dit deel telt: slingert de adstock of beta van een kanaal tussen de folds, dan hangt
  de schatting af van welke weken er toevallig in zaten. De puntvoorspelling kan er dan nog prima
  uitzien terwijl de toewijzing onbruikbaar is.

Kijk ook naar **CRPS** (`mmm.plot.cv_crps()`), dat de hele voorspelverdeling beoordeelt in plaats van
het gemiddelde, en eerlijke onzekerheid beloont.

**Kosten**: n folds betekent n fits. Gebruik een lichtere sampler voor CV en de volledige voor het
eindmodel.

---

## 3. Holdout

Eén weggehouden staart (de laatste 13–26 weken) is goedkoper dan volledige CV en beantwoordt een
smallere vraag. Handig als poort vóór een dure CV-run.

Meridian ondersteunt dit direct via `holdout_id`: een masker over (geo, tijd) dat de KPI uit de
training haalt maar **de media erin houdt**, zodat adstock goed doorloopt in de weggehouden periode.
Dat detail telt: de data simpelweg afknippen zet de carryover die de holdout in loopt op nul, en laat
het model slechter lijken dan het is.

Robyn's `ts_validation = TRUE` houdt een staart apart en zoekt `train_size` als hyperparameter.

---

## 4. Weerleggingstests

Geleend uit de causale inferentie: maak bewust iets kapot en kijk of het model goed reageert. Een
model dat slaagt voor een test waarop het hoort te falen, is niet gevalideerd maar onweerlegbaar.

| Test | Werkwijze | Geslaagd als |
|---|---|---|
| **Placebo-behandeling** | Vervang de spend van een kanaal door willekeurige ruis met dezelfde verdeling | Het effect valt terug tot ~0 |
| **Willekeurige gemeenschappelijke oorzaak** | Voeg een irrelevante willekeurige control toe | De kanaalschattingen bewegen nauwelijks |
| **Deelverzameling** | Fit opnieuw op willekeurige deelverzamelingen van 80% (met behoud van tijdsvolgorde) | Schattingen blijven binnen hun credible intervals |
| **Niet-waargenomen confounder** | Simuleer een confounder die samenhangt met spend en target | Laat zien hoeveel vertekening een aannemelijke weggelaten variabele kan geven |
| **Ruis toevoegen** | Voeg meetruis toe aan een kanaal | Het effect zwakt geleidelijk af, niet grillig |
| **Tijdverschuiving** | Verschuif de spend van één kanaal een paar periodes | Het effect daalt; zo niet, dan fit het model iets anders dan dat kanaal |

De tijdverschuivingstest is het meest informatief en wordt het minst gebruikt. Blijft de schatting
voor TV gelijk als je de TV-spend drie weken verschuift, dan wijst het model niet TV aan maar iets
waarmee TV samenhangt, meestal het seizoen.

**Schets van een placebotest:**

```python
X_placebo = X.copy()
rng = np.random.default_rng(0)
X_placebo["tv_spend"] = rng.permutation(X["tv_spend"].values)   # keeps the marginal, breaks the timing
mmm_placebo = make_mmm(); mmm_placebo.fit(X_placebo, y, ...)
# The placebo channel's contribution should be indistinguishable from zero.
```

---

## 5. Parameters terugvinden op gesimuleerde data

De enige manier om de *machinerie* te controleren in plaats van het *model*: maak data uit bekende
parameters, fit, en kijk of de ware waarden binnen de posterior vallen.

```
1. Choose true alpha, lam, beta per channel, plus a baseline and seasonality.
2. Simulate spend with realistic flighting and realistic correlation between channels.
3. Generate the target through the same adstock/saturation the model will use.
4. Fit the model.
5. Check the true values against the posterior intervals.
```

(Kies ware waarden per kanaal plus baseline en seizoen, simuleer realistische spend, maak de target
met dezelfde adstock en saturation als het model, fit, en vergelijk de ware waarden met de
posterior-intervallen. De demodata in `data/demo/` is precies zo'n set: de bekende ROAS staat in
CLAUDE.md, regel 9.)

Wat dit vangt en niets anders:

* **Fouten in teken en schaal** in je eigen pijplijn.
* **Hoeveel collineariteit je opzet aankan.** Simuleer twee kanalen met correlatie 0,9 en kijk of het
  terugvinden mislukt. Meestal wel, en dat vertelt je wat je echte model wel en niet kan scheiden.
* **Of je priors sterk genoeg zijn om ertoe te doen**, door te simuleren vanuit een waarheid die ermee
  in strijd is.
* **Of een experiment zou helpen**, door een gesimuleerde lift test toe te voegen en het interval te
  zien krimpen.

Simulation-based calibration is de strenge versie: herhaal over veel prior-draws en controleer dat de
rang van de ware waarde binnen de posterior uniform verdeeld is. Duur, maar de enige manier om te
bewijzen dat een modelimplementatie klopt.

---

## 6. Stabiliteit

**Tussen verversingen.** Fit de kwartaalverversing en vergelijk bijdragen en ROAS per kanaal met het
vorige kwartaal. Grote schommelingen met maar 13 weken nieuwe data betekenen dat het model het
antwoord niet kan aanwijzen: kleine verstoringen verschuiven een verdeling die op het scherpst van de
snede ligt. Stakeholders zien dit eerder dan jij, en het vernietigt vertrouwen sneller dan een breed
interval.

**Tussen opzetten.** Fit een kleine set redelijke alternatieven en vergelijk de *conclusies*, niet de
fit:

* Fourier-orde 4 of 8
* Vaste intercept of een die in de tijd varieert
* Kanalen samengevoegd of apart
* Logistic of Hill saturation
* Normal of StudentT likelihood

Blijft "meer TV, minder affiliate" in al die opzetten staan, dan is het een stevig advies. Loopt de
ROAS van TV over de opzetten van 1,2 tot 4,0, dan is het eerlijke eindproduct die bandbreedte plus een
testvoorstel, niet het getal uit je favoriete opzet.

Dit is het nuttigste wat je vóór een presentatie kunt doen, en ook wat het vaakst wordt overgeslagen
omdat het een ongemakkelijk antwoord geeft.

---

## 7. Modellen vergelijken

```python
import arviz as az
az.compare({"baseline": idata_a, "with_trend": idata_b})   # az.waic was removed in ArviZ 1.x
```

LOO op een tijdreeks is te optimistisch: het laat losse punten weg uit een reeks die in de tijd
samenhangt, dus een model dat lokale structuur uit het hoofd leert, scoort goed. Gebruik het als
beslisser tussen vergelijkbare modellen, nooit als vervanging van time-slice CV. Controleer de
Pareto-k-waarden; een hoge k betekent dat de benadering zelf onbetrouwbaar is.

En onthoud: een betere voorspelscore betekent geen betere toewijzing. Een model met een flexibele
baseline wint meestal op LOO en wijst minder aan media toe. Alleen op LOO kiezen duwt je stelselmatig
naar modellen die zeggen dat marketing niets doet.

---

## 8. Controles die geen statistiek zijn

Goedkoop, snel, en ze vangen meer echte fouten dan al het bovenstaande:

* **Bouwen de bijdragen de target weer op?** Bij een identity-link moeten ze precies optellen. Bij een
  log-link niet, om een bekende reden.
* **Is de baseline ooit negatief?** Blokkerende fout. Zie de skill over de baseline.
* **Is een kanaal negatief?** Media-effecten horen dat niet te zijn.
* **Pakt één kanaal >70% van het media-effect bij drie of meer kanalen?** Kenmerk van collineariteit.
* **Zijn de afgeleide CPA's aannemelijk naast wat het bedrijf weet?** Een afgeleide CPA van een tiende
  van de bekende gemengde CPA is ergens een schaalfout.
* **Herkent het marketingteam het verhaal?** Niet doorslaggevend (het hele punt kan zijn een
  overtuiging omver te werpen), maar een model dat alles tegenspreekt wat iedereen weet, is vaker
  kapot dan revolutionair.

---

## 9. Een validatieplan naar verhouding van de beslissing

| Beslissing die op het spel staat | Minimale validatie |
|---|---|
| Verkennend, richtinggevend | Convergence + fit op de trainingsdata + controle van de baseline |
| Tactische herverdeling binnen een kanaal | + time-slice CV, stabiliteit van de parameters |
| Jaarlijks budget vaststellen | + gevoeligheid voor de opzet, weerleggingstests, stabiliteit tussen verversingen |
| Op directieniveau of contractueel | + minstens één kalibrerend experiment per groot kanaal |

De kosten van validatie horen mee te groeien met de grootte van de beslissing. Een kwartaalverschuiving
van 5% van het budget heeft geen simulation-based calibration nodig; een investeringsplan van drie jaar
verdient niet minder dan een experiment.

---

## 10. Eerlijk over validatie rapporteren

Zeg wat wel en wat niet is gevalideerd:

> *Time-slice CV over 4 folds: gemiddelde R² op nieuwe data 0,71 tegenover 0,84 op de trainingsdata
> (gat 0,13). De adstock- en saturation-parameters waren stabiel over de folds voor TV, Meta en search;
> de schatting voor buitenreclame bewoog tussen folds meer dan zijn interval en moet als richting
> worden gelezen. De conclusies zijn getoetst tegen zes andere opzetten: het advies om budget van
> affiliate naar prospecting te verschuiven bleef in alle zes staan; de ROAS van TV liep daarover van
> 1,6 tot 2,4. TV en Meta zijn gekalibreerd met geo-holdouts; geen ander kanaal is getest.*

Die alinea is meer waard dan drie pagina's grafieken. Hij vertelt een beslisser precies hoeveel hij
elk getal kan vertrouwen, en meer heeft hij van een validatiehoofdstuk niet nodig.

---

## Verwante skills

`mmm-modelcontrole` voor convergence en de automatische controles;
`mmm-testen-en-kalibreren` voor niveau 5; `mmm-oorzaak-en-gevolg` voor de aannames die
weerleggingstests onderzoeken; `mmm-stapsgewijs-verbeteren` voor het toernooi, dat op CV moet worden
gescoord, niet op de fit.
