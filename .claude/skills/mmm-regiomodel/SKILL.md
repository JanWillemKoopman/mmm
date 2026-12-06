---
name: mmm-regiomodel
description: |
  Hiërarchisch MMM over meerdere regio's (geo-panel): wanneer regiodata helpt, hoe pooling werkt, eisen aan de data, en de uitvoering in pymc-marketing 1.x en Meridian. Gebruik bij een dataset met DMA's, regio's of landen, bij de keuze tussen een landelijk model en een panelmodel, bij landelijk ingekochte media in een regiomodel, of bij het onderzoeken van problemen met pooling, overloop (spillover) of een niet-rechthoekig panel.
---

# MMM over meerdere regio's (geo-panel)

Een geo-panel is de goedkoopste manier om statistische power te kopen in een MMM. Vijftig regio's
over 104 weken zijn 5.200 waarnemingen tegenover 104 landelijke. En belangrijker: verschillen in
mediadruk tussen regio's zijn informatie die landelijk optellen helemaal weggooit.

---

## 1. Wanneer een panel zijn complexiteit waard is

**Gebruik er een als:**
* De mediadruk echt verschilt tussen regio's (door targeting, of door hoe landelijke inkoop landt).
* Je geo-experimenten wilt draaien of hebt gedraaid: het panel is de logische plek om ze te
  kalibreren.
* De landelijke spend bijna vlak is, maar de spend per regio niet. Dat komt vaak voor en is het
  sterkste argument: een kanaal dat landelijk niet te identificeren is, is dat over regio's vaak wel.
* Je adviezen per regio nodig hebt.

**Blijf landelijk als:**
* Media landelijk wordt ingekocht en overal gelijk landt. Die naar regio's verdelen op bevolking
  voegt geen informatie toe en verzint een variabele.
* De targetdata per regio veel ruis heeft of deels is ingevuld.
* Er minder dan ongeveer 5 regio's zijn: pooling heeft genoeg eenheden nodig om de variatie tussen
  regio's te schatten, en met een handvol verschilt het model nauwelijks van een landelijk model.

---

## 2. Wat pooling eigenlijk doet

Elke regio krijgt eigen parameters, getrokken uit een gedeelde verdeling:

```
alpha_g ~ Normal(mu_alpha, sigma_alpha)     for each geo g
```

`sigma_alpha` wordt geschat, en daar gaat het om: de data bepaalt hoeveel regio's verschillen.

* Kleine `sigma_alpha` → regio's lijken op elkaar → sterke krimp naar het gedeelde gemiddelde → een
  kleine regio leent kracht van de rest.
* Grote `sigma_alpha` → regio's verschillen echt → weinig krimp.

Dat is altijd beter dan de twee alternatieven. Alles samenvoegen (een landelijk model) neemt aan dat
regio's gelijk zijn; elke regio apart fitten neemt aan dat ze niets delen en geeft onrustige
schattingen voor kleine regio's. De hiërarchie zit ertussenin en laat de data kiezen waar.

**Weging naar bevolking.** Targets per regio schalen met de bevolking, en dat is een storende
dimensie, geen media-effect. Meridian regelt dit zelf en vraagt een bevolkingskolom. Modelleer in
pymc-marketing waarden per inwoner, of neem de bevolking op als control.

---

## 3. Eisen aan de data

* **Rechthoekig.** Elke cel (regio, datum) moet bestaan. Geen van beide frameworks vult zelf aan.
* **Dezelfde definitie van de target** in alle regio's. Een ander verkoopsysteem in één markt is een
  meetverschil dat het model leest als een mediaverschil.
* **Spend per regio** voor kanalen die per regio in te kopen zijn. Verdeel landelijke inkoop op
  bevolking of op een maat voor bereik, en leg vast dat het een aanname is. Een landelijke inkoop
  verdeeld op bevolking draagt geen informatie tussen regio's, dus kan dat kanaal er niet mee worden
  geïdentificeerd.
* **Bevolking** per regio.
* **Genoeg regio's**: minimaal 5, 20+ is ruim.

```python
from mmm_ai.data_prep import reindex_complete
df = reindex_complete(df, spec)     # inserts missing cells as NaN, then impute per role
```

**Overloop (spillover).** Aangrenzende gebieden delen media, forensen en bezorggebieden. Een
geo-holdout in één gebied lekt naar de buren, en dat verkleint het gemeten effect. Opties:
bufferregio's buiten beide groepen laten; grotere, minder verbonden eenheden gebruiken; of de
overloop uitdrukkelijk modelleren. Leg de aanname in elk geval vast.

---

## 4. pymc-marketing 1.x

In 1.x **is** het multidimensionale MMM het MMM: regio is een volwaardige dimensie.

```python
from pymc_marketing.mmm import MMM, GeometricAdstock, LogisticSaturation

mmm = MMM(
    date_column="date",
    channel_columns=["tv_grps", "sem_spend"],
    target_column="revenue",
    adstock=GeometricAdstock(l_max=12),
    saturation=LogisticSaturation(),
    control_columns=["price_index"],
    yearly_seasonality=6,
    dims=("geo",),          # TUPLE — a bare string iterates into characters
)
mmm.fit(X, y, draws=1000, tune=1500, chains=4)
```

`X` moet de regiokolom als categorie bevatten. Elke parameter (intercept, kanaal-beta's, adstock,
saturation, sigma) krijgt een index per regio, met hiërarchische priors. `dims=("geo", "brand")`
breidt uit naar elk aantal paneldimensies.

Kosten: het aantal parameters groeit met het aantal regio's, dus samplen is trager en het geheugen
groter. Begin met een deel van de regio's om de pipeline te controleren vóór de volledige run.

## Meridian

Meridian is voor dit geval gebouwd.

```python
coord_to_columns = load.CoordToColumns(
    time="date", geo="dma", kpi="revenue", population="population", ...
)
spec = model_spec.ModelSpec(
    media_effects_dist="log_normal",   # geo random effects; or "normal"
    unique_sigma_for_each_geo=False,
    baseline_geo=None,                 # defaults to the largest-population geo
    knots=13,                          # NOT None — see below
    control_population_scaling_id=np.isin(data.control_variable, per_capita_controls),
)
```

Drie instellingen die ertoe doen:

* **`knots`.** `knots=None` in een regiomodel betekent **één knot per periode**: de meest flexibele
  baseline die er is, die bijna alles kan opslokken wat media zou verklaren. Zet hem altijd
  uitdrukkelijk, of gebruik `enable_aks=True`.
* **`media_effects_dist`.** `"log_normal"` (standaard) houdt de regio-effecten positief;
  `"normal"` laat negatieve effecten per regio toe, en dat wil je voor media zelden.
* **`baseline_geo`.** De referentie voor de dummycodering van regio's. De standaard (grootste
  bevolking) is meestal goed; een kleine of afwijkende regio als referentie maakt de andere
  intercepts moeilijker te lezen.

## Robyn

**Geen hiërarchisch regiomodel.** Tel op naar landelijk, of fit één model per regio en verlies alle
pooling. Doet de regiostructuur ertoe, dan is Robyn het verkeerde gereedschap.

---

## 5. Geo-experimenten en panels samen

Hier verdient het panel zichzelf terug. Een geo-holdout levert precies wat een hiërarchisch model
wil: een kanaal uitgezet in bekende regio's op bekende datums, met vergelijkbare controleregio's in
hetzelfde model.

* pymc-marketing: `add_lift_test_measurements` neemt één kolom per modeldimensie, zodat de
  constraint geldt voor de regio's die de test draaiden.
* Meridian: `roi_calibration_period` beperkt de ROI-prior tot de geteste periode.

Geotests draaien zonder panelmodel gooit het grootste deel van hun waarde weg: je meet één getal en
kunt het niet doortrekken naar andere markten.

---

## 6. Diagnose die specifiek is voor panels

| Controle | Welk probleem het vangt |
|---|---|
| Rijen per regio | Niet-rechthoekig panel; een regio met een deel van de geschiedenis |
| CV van de target per regio | Een regio met een bijna constante of grotendeels nul-target die niets bijdraagt |
| Aandeel spend per regio | Eén dominante regio die de hele schatting draagt |
| Posterior van `sigma_alpha` | Bijna nul betekent dat pooling is ingestort tot landelijk: het panel voegde niets toe |
| Residuen per regio | Een regio die het model stelselmatig mist, meestal door een lokale factor |
| VIF per regio | Collinearity die het landelijk optellen verborg |

Is `sigma_alpha` voor elk kanaal vrijwel nul, dan gedragen de regio's zich gelijk en levert het
panel wel precisie maar geen nieuwe structuur. Dat is nog steeds de moeite waard, maar zeg het, in
plaats van inzicht per regio te claimen dat het model niet heeft.

---

## 7. Veelvoorkomende fouten

| Symptoom | Oorzaak |
|---|---|
| De constructor doet vreemd, coords lijken losse letters | `dims="geo"` in plaats van `dims=("geo",)` |
| De fit mislukt op de vorm | Het panel is niet rechthoekig |
| De baseline slokt alles op (Meridian) | `knots=None` in een regiomodel |
| Eén regio domineert | Geen weging naar bevolking, of één heel grote markt |
| Een landelijk ingekocht kanaal is niet geïdentificeerd | Spend verdeeld op bevolking heeft geen variatie tussen regio's |
| Samplen is heel traag | Parameters groeien met regio's; eerst minder regio's of kanalen om te controleren |
| Regio-effecten verschillen onaannemelijk veel | `media_effects_dist="normal"` laat negatieve toe, of te weinig periodes per regio |

---

## Verwante skills

`mmm-softwarekeuze` voor de keuze tussen Meridian en pymc-marketing;
`mmm-testen-en-kalibreren` voor geotests; `mmm-dataset-bouwen` voor het bouwen van een rechthoekig
panel; `mmm-basislijn-en-trend` voor de keuze van de knots.
