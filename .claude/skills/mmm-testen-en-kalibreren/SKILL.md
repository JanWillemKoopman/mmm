---
name: mmm-testen-en-kalibreren
description: |
  Incrementaliteitsexperimenten ontwerpen en de uitkomsten in een MMM verwerken. Gebruik bij het plannen van een geo-holdout, een matched-market-test, een ghost-ads- of conversion-lift-studie, het bepalen van de omvang van een experiment, het omzetten van een lift-uitkomst naar een voorwaarde in het model, het kalibreren met add_lift_test_measurements in pymc-marketing, ROI-priors in Meridian of calibration_input in Robyn, of bij het naast elkaar leggen van een MMM en cijfers van platforms of experimenten.
---

# Experimenteren en kalibreren

Een MMM zonder experiment is een redenering op basis van correlatie. Meerdere heel verschillende
toewijzingen passen even goed op dezelfde historische data; de toewijzing die het model meldt, is de
toewijzing die de priors toevallig liever hadden. Een experiment beslecht dat met een meting, en is het
verschil tussen een model dat je kunt verdedigen en een model dat je alleen kunt laten zien.

Dit is het werk met de grootste hefboom in een MMM. Eén goede geo-test verschuift het credible
interval van een kanaal meer dan welke hoeveelheid modelafstelling ook.

---

## 1. Waarom een MMM op alleen waarnemingen incrementaliteit niet kan beslechten

Drie problemen, en meer data lost geen ervan op:

* **Confounding.** Budgetten stijgen als men meer vraag verwacht. Het model ziet spend en verkoop
  samen bewegen en kan niet zien wat wat veroorzaakte.
* **Collineariteit.** Kanalen worden samen gepland en samen ingezet. Hangen twee kanalen samen met
  0,9, dan zit de informatie om hun effecten te scheiden niet in de data; de prior doet het scheiden.
* **Selectie door targeting.** Retargeting en brand search bereiken mensen die toch al zouden
  converteren. Hun bijdrage uit waarnemingen is echte correlatie, en grotendeels niet extra.

Een experiment maakt variatie die *los staat van de vraag*: dat is de hele truc. De rest van deze
skill is boekhouding.

---

## 2. Ontwerpen

| Ontwerp | Hoe het werkt | Het best voor | Belangrijkste beperking |
|---|---|---|---|
| **Geo-holdout** | Zet een kanaal uit in een willekeurige deelverzameling van geo's | Elk kanaal dat per geo is in te kopen | Genoeg vergelijkbare geo's nodig; overloop over grenzen |
| **Matched-market** | Maak paren van vergelijkbare markten, behandel er één per paar | Weinig geo's, of geen willekeurige toewijzing | Hoe goed de paren passen bepaalt alles |
| **Synthetic control** | Bouw een gewogen combinatie van controlegeo's die de behandelde nabootst | Eén grote behandelde markt | Lange voorperiode nodig; gaat ervan uit dat de gewichten blijven kloppen |
| **Ghost ads / PSA** | Leg vast welke gebruikers de advertentie *zouden* hebben gezien; vergelijk met hen | Platforms met een veiling (Meta, Google, YouTube) | Door het platform uitgevoerd; je kunt het tegenfeitelijke niet controleren |
| **Conversion lift** | Gerandomiseerde holdout, uitgevoerd door het platform | Hetzelfde | Hetzelfde, plus: het platform kijkt zijn eigen huiswerk na |
| **Switchback** | Wissel in dezelfde markt in de tijd af tussen aan en uit | Alleen kanalen die snel werken | Carryover vervuilt de periodes ernaast: onbruikbaar voor TV of buitenreclame |
| **Budget-split / geschaald** | Verschillende spendniveaus over geo's | De *curve* schatten, niet maar één punt | Meerdere groepen nodig; duurder |

**Geef de voorkeur aan geo-tests voor het kalibreren van een MMM.** Ze meten dezelfde grootheid die het
MMM schat (het totale extra effect op de zakelijke uitkomst), op hetzelfde niveau. Lift-studies van
platforms meten een conversie zoals het platform die definieert, voor gebruikers die het platform
toeschrijft: een andere grootheid, vaak op een andere uitkomst, en niet zomaar uitwisselbaar.

**Switchbacks en carryover gaan niet samen.** Is de halfwaardetijd van een kanaal twee weken, dan is
een aan-week vervuild door de uit-week ervoor. Beperk switchbacks tot kanalen waarvan het effect in
wezen binnen de periode valt, en gebruik ook dan periodes van meerdere halfwaardetijden.

---

## 3. Een test ontwerpen die echt iets beslecht

**Begin bij de beslissing, niet bij het ontwerp.** "Moeten we hier € 2 mln per jaar aan blijven
uitgeven?" vraagt een test die een ROAS van 0,8 kan onderscheiden van 1,5. "Hoeveel moeten we
uitgeven?" vraagt meerdere spendniveaus, geen aan/uit-test.

**Power.** De kleinste zichtbare lift schaalt met de ruis in de uitkomst en het aantal geo's. Ruwweg,
voor een geo-test met twee groepen:

```
detectable_lift ≈ z * sd(geo-level outcome) * sqrt(2 / n_geos_per_arm)
```

De praktische gevolgen:

* De kleinste zichtbare lift halveren vraagt vier keer zoveel geo's.
* Langere tests helpen door meer periodes én meer opgebouwd effect, maar een test korter dan ~3
  halfwaardetijden meet een afgekapt effect en onderschat het kanaal.
* Test eerst een kanaal waar je een *groot* effect verwacht. Een nul-uitkomst op een test met te weinig
  power voor een klein kanaal vertelt je niets en kost hetzelfde.

**Toewijzing.** Loot de geo's, gestratificeerd naar grootte en naar het basisniveau van de uitkomst.
Laat het mediateam niet kiezen welke markten in de holdout gaan: ze kiezen de markten waar ze het minst
om geven, en dat hangt samen met de respons.

**Voorperiode.** Verzamel minstens 8–12 weken data uit de voorperiode om te controleren dat de trends
gelijk lopen, en om zo nodig een synthetic control te fitten.

**Vervuiling om rekening mee te houden**: overloop tussen aangrenzende regio's; landelijke inkoop die
niet per geo uit te zetten is; het verkoopteam in de behandelde markt dat compenseert; een actie die
tegelijk loopt.

---

## 4. Wat je vastlegt

Om een experiment een voorwaarde in het model te laten worden, heb je **alles** hiervan nodig:

| Veld | Betekenis | Waarom het nodig is |
|---|---|---|
| `channel` | Welk modelkanaal het testte | Koppelt de voorwaarde aan een curve |
| `x` (`baseline_spend`) | Spendniveau waar de test vanaf begon | Bepaalt het punt op de saturation-curve |
| `delta_x` (`spend_during_test`) | De extra spend die werd beoordeeld | De curve wordt vastgepind tussen `x` en `x + delta_x` |
| `delta_y` (`lift_absolute`) | De gemeten extra eenheden van de target | De meting zelf |
| `sigma` (`lift_se`) | Standaardfout van de lift | Hoe hard het model moet worden getrokken |
| datums | Venster van de test | Afbakening, en controle tegen de spenddata |
| ontwerp | Hoe hij is uitgevoerd | Weging naar geloofwaardigheid |

**`sigma` is niet optioneel en mag niet worden verzonnen.** Die bepaalt of de voorwaarde een duwtje of
een bevel is. Een test gemeld als "+8% lift, 90%-interval [2%, 14%]" wordt in absolute eenheden
`sigma ≈ (upper − lower) / (2 × 1.645)`. Een test zonder onzekerheid is geen meting.

Een uitkomst met een puntschatting maar zonder interval kan nog steeds een **prior** voeden (zie §6),
maar kan geen term in de likelihood zijn.

Veelgemaakte fouten: een procentuele lift vastleggen zonder de basis (onbruikbaar); omzet vastleggen
terwijl de target van het model conversies is (eenheden kloppen niet); de *totale* spend vastleggen in
plaats van de *extra* spend die de test beoordeelde.

---

## 5. pymc-marketing kalibreren

Het model moet eerst gebouwd zijn: de voorwaarde hangt aan de graaf.

```python
mmm.build_model(X, y)

df_lift = pd.DataFrame([
    {"channel": "tv",     "x": 0.0,      "delta_x": 60_000.0, "delta_y": 1_500.0, "sigma": 400.0},
    {"channel": "social", "x": 40_000.0, "delta_x": 20_000.0, "delta_y":   380.0, "sigma": 150.0},
])
mmm.add_lift_test_measurements(df_lift)      # dist=pmd.Gamma by default
mmm.fit(X, y, draws=2000, tune=3000, chains=4, target_accept=0.95)
```

Wat het doet:

```
model_estimated_lift = saturation(x + delta_x) - saturation(x)
observed:  dist(|model_estimated_lift|, sigma) ~ |delta_y|
```

Het legt de *vorm van de responscurve* vast op een gemeten punt. Twee gevolgen die het begrijpen waard
zijn:

* Het beperkt de saturation, niet de adstock. Een test die korter liep dan het carryover-venster mat
  een afgekapt effect, en de voorwaarde trekt de curve dan omlaag. Laat de test lang genoeg lopen, of
  corrigeer `delta_y` voor de staart die je niet zag.
* De eenheden moeten bij de schaal van het model passen. Is je kanaalkolom impressions, dan zijn `x` en
  `delta_x` impressions, geen euro's. `pymc_marketing.mmm.lift_test.scale_lift_measurements` helpt.

Voeg meerdere tests toe met verschillende `name=`-argumenten. Kalibreer in plaats daarvan op ROAS of
kosten per target met `mmm.add_cost_per_target_calibration(...)`.

Voor elk item in `mmm.dims` moet een kolom met die paneldimensie in `df_lift` staan: een geo-test
beperkt de geo's waarin hij liep.

## Meridian kalibreren

Meridian drukt media-effecten uit in ROI, dus kalibreren betekent de prior zetten:

```python
import numpy as np, tensorflow_probability as tfp
from meridian.model import prior_distribution, spec as model_spec
tfd = tfp.distributions

# 90% of the mass inside the test's confidence interval, per channel.
prior = prior_distribution.PriorDistribution(
    roi_m=tfd.LogNormal(roi_mu, roi_sigma, name="roi_m"),
)
spec = model_spec.ModelSpec(
    prior=prior,
    media_prior_type="roi",
    roi_calibration_period=calibration_mask,   # (n_media_times, n_media_channels) bool
)
```

`roi_calibration_period` beperkt de ROI-prior tot het venster dat de test echt besloeg; dat telt als
een kanaal maar in één kwartaal is getest. De standaard `roi_m` in Meridian is `LogNormal(0.2, 0.9)`:
een mediane ROI rond 1,2 met een 90%-bereik van ruwweg 0,3–5,3. Die standaard laten staan op een
kanaal dat je hebt gemeten, gooit de meting weg.

Hulpfuncties: `prior_distribution.lognormal_dist_from_range(low, high, mass_percent=0.9)` en
`lognormal_dist_from_mean_std(mean, std)`.

## Robyn kalibreren

```r
calibration_input <- data.frame(
  channel = c("tv_spend"),
  liftStartDate = as.Date("2025-03-03"),
  liftEndDate   = as.Date("2025-04-14"),
  liftAbs = 1500, spend = 60000, confidence = 0.9,
  metric = "revenue", calibration_scope = "immediate"
)
InputCollect <- robyn_inputs(InputCollect = InputCollect,
                             calibration_input = calibration_input)
```

Robyn voegt MAPE tegenover de lift toe als **derde optimalisatiedoel**, naast NRMSE en DECOMP.RSSD. Het
*geeft* dus *de voorkeur aan* modellen die met je test kloppen, maar *eist* het niet: een echt zwakkere
voorwaarde dan een term in een Bayesiaanse likelihood. `confidence < 0.8` geeft een waarschuwing over
lage zekerheid.

---

## 6. Als je een getal hebt maar geen bruikbare meting

Niet elke uitkomst kan een term in de likelihood zijn. Val terug in deze volgorde:

1. **Puntschatting + interval** → een informatieve ROI-prior (Meridian direct; pymc-marketing via een
   strakkere `saturation_beta` die uit de ROI volgt).
2. **Alleen een puntschatting** → een prior rond dat punt met een bewust brede sigma, en een noot dat
   de breedte een gok is.
3. **Een richting** ("duidelijk positief", "geen zichtbaar effect") → een tekenvoorwaarde of een prior
   met het meeste gewicht onder 1,0.
4. **Een getal van een platform** → behandel het als bovengrens, niet als meting. Attributie van een
   platform telt conversies die het ziet en claimt gebruikers die het targette; beide blazen op.

Zet de last-click-ROAS van een platform nooit om in een kalibratievoorwaarde. Die meet een andere
grootheid, en hem in een MMM vastzetten witwast een bijeffect van attributie tot een oorzakelijke
bewering.

---

## 7. Een MMM en een experiment met elkaar laten kloppen

Ze zullen het oneens zijn. Dat is informatie, geen mislukking.

| Patroon | Waarschijnlijke verklaring |
|---|---|
| MMM > experiment | Confounding: het model geeft media de eer van de vraag. Of het testvenster was korter dan de carryover, waardoor het gemeten effect is afgekapt |
| MMM < experiment | Het kanaal is slecht aan te wijzen (vlakke spend, collineariteit) en de prior trekt het omlaag. Of de testperiode was ongewoon effectief (creatie, seizoen) |
| Beide breed, overlappend | Klopt met elkaar. Kalibreer en ga verder |
| Beide smal, zonder overlap | Met een van beide is iets mis. Controleer eenheden, datums en welke uitkomst elk mat, voordat je aan het model komt |

**Controleer eerst de saaie dingen.** In de praktijk komen de meeste verschillen door eenheden die niet
kloppen (omzet tegenover conversies), datums die niet aansluiten (factuur tegenover levering), of een
test die maar een deel besloeg van het kanaal dat het model als één geheel behandelt.

---

## 8. Een meetprogramma opbouwen

Eén test kalibreert één kanaal op één spendniveau op één moment. Een meetpraktijk ontstaat door een
vast ritme:

* **Prioriteer op onzekerheid × spend.** Test het kanaal waar een fout antwoord het meest kost: meestal
  kanalen met veel spend en een brede posterior, of kanalen die altijd aan staan en die het model
  helemaal niet kan aanwijzen.
* **Wissel af.** Effecten verliezen hun zeggingskracht als creatie, platforms en concurrenten
  veranderen. Een test van drie jaar geleden is zwak bewijs over vandaag.
* **Test de curve, niet alleen het punt.** Meerdere spendniveaus over geo's wijzen de saturation aan,
  en die heeft een budgetoptimizer echt nodig. Eén aan/uit-test pint één punt vast en laat de vorm aan
  de prior over.
* **Leg de analyse vooraf vast.** Kies de uitkomst, het venster en de vergelijking voordat je
  uitkomsten ziet, anders meet je je eigen flexibiliteit.
* **Houd een register bij.** Het blok `experiments:` in de spec is dat register: kanaal, ontwerp,
  datums, lift, standaardfout, bron. Het voedt de kalibratie automatisch en overleeft personeelswissels.

```yaml
experiments:
  - channel: tv_grps
    design: geo_holdout
    start_date: 2025-03-03
    end_date: 2025-04-14
    baseline_spend: 0
    spend_during_test: 60000
    lift_absolute: 1500
    lift_se: 400
    confidence: 0.9
    source: "Nielsen geo holdout, 20 DMAs, 10 treated"
    notes: "Ran 6 weeks vs a 3.5-week half-life; ~2 half-lives of tail unobserved."
```

`mmm_ai.fit_runner.run_fit` koppelt elk experiment met een volledige meting (`lift_absolute`,
`lift_se`, `spend_during_test`) als lift-test-voorwaarde, en legt in `metrics.json` vast welke zijn
gebruikt, en welke zijn weggelaten en waarom.

---

## 9. Een gekalibreerd model rapporteren

Zeg duidelijk welke kanalen gemeten zijn en welke afgeleid. Ze verdienen in het deck een verschillend
vertrouwen:

* *"TV en Meta zijn gekalibreerd met geo-holdouts van dit jaar. Hun ROAS-marges bevatten zowel de
  onzekerheid van het model als die van het experiment."*
* *"Buitenreclame en affiliate zijn nooit getest. Hun marges zijn wat het model uit historische
  variatie kan afleiden, en dat is voor buitenreclame beperkt omdat de spend bijna constant is. Lees ze
  als richting."*

En zeg wat je van mening zou doen veranderen: de test die de onzekerheid het meest zou verkleinen, wat
die kost, en welke beslissing hij zou vrijmaken.

---

## Verwante skills

`mmm-oorzaak-en-gevolg` voor waarom aanwijzen uit waarnemingen mislukt; `mmm-kanaaltypen` voor welke
kanalen het meest een test nodig hebben; `mmm-validatie` voor weerleggingstests als er geen experiment
is; `mmm-pymc-marketing-naslag` §6 voor de exacte API voor kalibratie.
