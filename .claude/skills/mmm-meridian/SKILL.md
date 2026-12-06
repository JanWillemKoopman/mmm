---
name: mmm-meridian
description: |
  Naslag en praktijkgids voor Google Meridian, gecontroleerd tegen google-meridian 1.8.0. Gebruik bij het bouwen, beoordelen of debuggen van een Meridian-model, het aansluiten van InputData en CoordToColumns, het zetten van ROI-, mROI- of contribution-priors, het instellen van knots en de specs voor adstock en saturation, het werken met reach-and-frequency-kanalen, het draaien van de Analyzer of BudgetOptimizer, of het omzetten van een model tussen Meridian en pymc-marketing.
---

# Google Meridian (gecontroleerd tegen v1.8.0)

Meridian is het open-source Bayesiaanse MMM van Google: TensorFlow Probability, standaard
geo-hiërarchisch, met media-effecten uitgedrukt **in ROI** in plaats van in een coëfficiënt. Die laatste
keuze is de belangrijke: de prior zit direct op het getal waar stakeholders over discussiëren.

Installeren: `pip install google-meridian` (Python ≥ 3.10; haalt TensorFlow 2.21 en een vastgezette
`tfp-nightly` binnen). GPU: `google-meridian[and-cuda]`. Er is ook een extra `[jax]`.

---

## 1. Wanneer Meridian de juiste keuze is

**Kies Meridian als:**
* Je een geo-panel met bevolkingsdata hebt. Hiërarchische geo-pooling is de kern en de belangrijkste
  reden om het te kiezen.
* Reach en frequentie ertoe doen. Meridian is het enige grote open framework dat RF ingebouwd
  modelleert en antwoord geeft op "welke frequentie moeten we inkopen?".
* Je ROI-priors wilt. Kalibreren op een geo-experiment is dan een prior van één regel in plaats van
  een coëfficiënt die je terug moet rekenen.
* Organische media en niet-media-behandelingen in de opbouw apart moeten blijven van betaalde media.
* Je een ingebouwde EDA-vangrail wilt die weigert data met ernstige problemen te fitten.

**Kies iets anders als:**
* Het model landelijk is zonder geo-dimensie: dan verlies je het grootste voordeel en houd je de
  afhankelijkheid van TensorFlow.
* Je een multiplicatief model (log-link) nodig hebt. De mediatermen van Meridian zijn optelbaar.
* Je eigen likelihoods, willekeurige priors op willekeurige parameters of een mediatiestructuur nodig
  hebt. pymc-marketing is een gereedschapskist voor modelleren; Meridian is een goed ontworpen
  applicatie.
* Je specifiek Fourier-seizoen nodig hebt. Meridian gebruikt knots voor tijdseffecten.

---

## 2. Het datamodel

De `InputData` van Meridian maakt uitdrukkelijk onderscheid tussen soorten variabelen: het onderdeel
van de opbouw dat voorkomt dat een prijskolom een ROAS krijgt.

| Plek | Dims | Betekenis |
|---|---|---|
| `kpi` | (geo, time) | Uitkomst. `kpi_type` is `"revenue"` of `"non_revenue"` |
| `revenue_per_kpi` | (geo, time) | Waarde per KPI-eenheid; maakt van de ROI van een KPI die geen omzet is een geldbedrag |
| `population` | (geo,) | Verplicht voor geo-modellen; maakt schalen per inwoner mogelijk |
| `media` | (geo, media_time, channel) | Betaalde blootstelling (impressions, GRP's) |
| `media_spend` | (geo, time, channel) | Betaalde kosten |
| `reach`, `frequency`, `rf_spend` | (geo, ·, rf_channel) | Reach-and-frequency-kanalen |
| `organic_media` | (geo, media_time, channel) | Onbetaalde activiteit met carryover |
| `organic_reach`, `organic_frequency` | | Organische RF |
| `non_media_treatments` | (geo, time, channel) | Prijs, actie, distributie |
| `controls` | (geo, time, variable) | Confounders |

`n_media_times >= n_times`: media mogen eerder beginnen dan de KPI, zodat blootstelling van vóór het
venster de adstock de modelperiode in draagt. Dat is een echt voordeel: de meeste frameworks
verliezen de eerste `l_max` periodes aan een koude start.

```python
from meridian.data import load

coord_to_columns = load.CoordToColumns(
    time="date", geo="geo", kpi="revenue", population="population",
    revenue_per_kpi=None,
    media=["tv_grps", "yt_impressions"], media_spend=["tv_spend", "yt_spend"],
    reach=["ctv_reach"], frequency=["ctv_frequency"], rf_spend=["ctv_spend"],
    organic_media=["email_sends"],
    non_media_treatments=["price_index", "acv"],
    controls=["competitor_spend", "consumer_confidence"],
)
loader = load.DataFrameDataLoader(
    df=df, kpi_type="revenue", coord_to_columns=coord_to_columns,
    media_to_channel={"tv_grps": "TV", "yt_impressions": "YouTube"},
    media_spend_to_channel={"tv_spend": "TV", "yt_spend": "YouTube"},
)
data = loader.load()
```

Loaders: `DataFrameDataLoader`, `CsvDataLoader`, `XrDatasetDataLoader`. Het panel moet rechthoekig
zijn: elke cel (geo, tijd) aanwezig.

**Landelijke modellen** gebruiken één constante geo. Alles werkt; de hiërarchie doet dan niets.

---

## 3. `ModelSpec`

```python
from meridian.model import spec as model_spec

spec = model_spec.ModelSpec(
    prior=prior,                                   # PriorDistribution
    media_effects_dist="log_normal",               # or "normal"; geo random effects
    hill_before_adstock=False,
    max_lag=8,
    unique_sigma_for_each_geo=False,
    media_prior_type="roi",                        # roi | mroi | contribution | coefficient
    rf_prior_type="roi",
    roi_calibration_period=None,                   # (n_media_times, n_media_channels) bool
    rf_roi_calibration_period=None,
    organic_media_prior_type="contribution",       # contribution | coefficient
    organic_rf_prior_type="contribution",
    non_media_treatments_prior_type="contribution",
    non_media_baseline_values=None,                # float | "min" | "max" per channel
    knots=None,
    baseline_geo=None,
    holdout_id=None,                               # bool mask; excludes KPI, keeps media
    control_population_scaling_id=None,
    non_media_population_scaling_id=None,
    adstock_decay_spec="geometric",                # "geometric" | "binomial" | per-channel map
    saturation_spec="hill",                        # "hill" | "none" | per-channel map
    enable_aks=False,                              # automatic knot selection
)
```

### De vier soorten priors

| `media_prior_type` | Prior op | Gebruik als |
|---|---|---|
| `"roi"` (standaard) | Opbrengst per eenheid spend | Je verwachtingen over ROI of experimenten hebt. **Standaardkeuze.** |
| `"mroi"` | Marginale ROI bij de huidige spend | Het je om de volgende euro gaat, niet het gemiddelde |
| `"contribution"` | Aandeel in de uitkomst | Je denkt dat een kanaal ~x% van de verkoop maakt |
| `"coefficient"` | Direct `beta_m` | Je een model overzet dat in coëfficiënten is uitgedrukt |

`roi_calibration_period` beperkt de ROI-prior tot het venster dat een test echt besloeg: onmisbaar als
een kanaal maar in één kwartaal is getest.

### Knots: de instelling met de meeste gevolgen

`knots` bepaalt hoe flexibel de tijdseffecten zijn, en die vormen de baseline van Meridian.

* `knots=None` op een **geo**-model betekent **één knot per periode**: de flexibelste baseline die
  er is, die bijna alle variatie kan opslokken die media anders zouden verklaren.
* `knots=None` op een landelijk model betekent 1 (een constante).
* `knots=k` zet k knots op gelijke afstand; `knots=[0, 25, 51]` zet ze precies.
* `enable_aks=True` kiest het aantal automatisch; het geeft een fout als `knots` ook is gezet.

**Laat `knots=None` op een geo-model nooit staan zonder het bewust te kiezen.** Minder knots betekent
een stuggere baseline en meer variatie voor media; meer knots het omgekeerde. Dit is een prior over
hoeveel marketing doet, vermomd als gladheidsinstelling. Fit bij twee instellingen en vergelijk het
media-aandeel voordat je kiest.

### Adstock en saturation

`adstock_decay_spec`: `"geometric"` of `"binomial"`, voor alles of per kanaal. Er is geen
delayed/Weibull-optie: zet een verzoek om delayed om naar `"binomial"`, die een uitgestelde piek heeft,
en verwacht een iets andere vorm van de carryover dan bij een vergelijkbaar pymc-marketing-model.

`saturation_spec`: `"hill"` of `"none"`, voor alles of per kanaal. `"none"` past bij kanalen die echt
in hun lineaire bereik zitten.

`hill_before_adstock=False` (standaard) past eerst adstock toe. Geldt niet voor RF-kanalen.

---

## 4. Priors

`PriorDistribution` bevat een TFP-verdeling per familie van parameters. Standaardwaarden gecontroleerd
tegen 1.8.0:

| Parameter | Standaard | Betekenis |
|---|---|---|
| `roi_m`, `roi_rf` | `LogNormal(0.2, 0.9)` | ROI; mediaan ≈ 1,2, 90%-bereik ≈ 0,3–5,3 |
| `mroi_m`, `mroi_rf` | `LogNormal(0.0, 0.5)` | Marginale ROI |
| `contribution_m/rf/om/orf` | `Beta(1, 99)` | Aandeel in de bijdrage; gemiddeld 1% |
| `contribution_n` | `TruncatedNormal(0, 0.1, -1, 1)` | Bijdrage van niet-media, mag negatief zijn |
| `beta_m`, `beta_rf`, `beta_om`, `beta_orf` | `HalfNormal(5)` | Coëfficiënten (niet negatief) |
| `eta_m/rf/om/orf` | `HalfNormal(1)` | Schaal van het willekeurige effect per geo |
| `gamma_c`, `gamma_n` | `Normal(0, 5)` | Coëfficiënten van controls en niet-media |
| `xi_c`, `xi_n` | `HalfNormal(5)` | Hun schalen per geo |
| `alpha_m/rf/om/orf` | `Uniform(0, 1)` | Verval van de adstock |
| `ec_m`, `ec_om` | `TruncatedNormal(0.8, 0.8, 0.1, 10)` | Halve verzadiging van Hill |
| `ec_rf`, `ec_orf` | `LogNormal(0.7, 0.4)` verschoven met 0,1 | Halve verzadiging van Hill, RF |
| `slope_m`, `slope_om` | `Deterministic(1.0)` | Hill-helling vast → hol (concaaf) |
| `slope_rf`, `slope_orf` | `LogNormal(0.7, 0.4)` | Hill-helling, RF (S-curve toegestaan) |
| `knot_values` | `Normal(0, 5)` | Tijdseffecten |
| `tau_g_excl_baseline` | `Normal(0, 5)` | Geo-intercepts tegenover de basis-geo |
| `sigma` | `HalfNormal(5)` | Standaardafwijking van de residuen |

Let op: `slope_m` staat **vast op 1,0**: betaalde media krijgen een holle Hill-curve, geen S-curve,
tenzij je dat overschrijft. RF-kanalen mogen wel een S-curve, en dat is de juiste standaard gezien hoe
frequentie zich gedraagt.

Hulpfuncties om een prior uit te drukken zoals een mens dat zou doen:

```python
from meridian.model import prior_distribution as pd

pd.lognormal_dist_from_range(low=1.0, high=6.0, mass_percent=0.9)   # "ROAS is 1-6, 90% sure"
pd.lognormal_dist_from_mean_std(mean=3.0, std=1.0)
```

```python
import numpy as np, tensorflow_probability as tfp
tfd = tfp.distributions
# Channel order must match data.media_channel exactly.
prior = pd.PriorDistribution(roi_m=tfd.LogNormal([0.5, 0.2], [0.4, 0.9], name="roi_m"))
```

---

## 5. Fitten

```python
from meridian.model import model

mmm = model.Meridian(input_data=data, model_spec=spec)
mmm.sample_prior(500)
mmm.sample_posterior(n_chains=4, n_adapt=500, n_burnin=500, n_keep=1000, seed=1)
health = mmm.review()          # post-fit health checks -> mmm.health_summary
# or: mmm.sample_posterior_and_review(...)
model.save_mmm(mmm, "model.pkl")
```

`n_chains` accepteert een lijst (bijvoorbeeld `[2, 2]`) om het samplen in losse aanroepen te splitsen
en het geheugengebruik te begrenzen. `posterior_thinning()` maakt een grote posterior kleiner voor
verdere analyse.

**De EDA-vangrail.** Meridian draait vóór het fitten eigen controles en weigert door te gaan bij
ernstige bevindingen. Soorten controles: `PAIRWISE_CORRELATION`, `STANDARD_DEVIATION`,
`MULTICOLLINEARITY`, `KPI_INVARIABILITY`, `COST_PER_MEDIA_UNIT`,
`VARIABLE_GEO_TIME_COLLINEARITY`, `POPULATION_CORRELATION`, `PRIOR_PROBABILITY`,
`DATA_ADEQUACY`. Lees `mmm.eda_outcomes` in plaats van om een weigering heen te werken: de controles
sluiten nauw aan op de problemen die zeker ogende maar foute MMM's opleveren.

---

## 6. Analyse

```python
from meridian.analysis import analyzer, optimizer, summarizer, visualizer

an = analyzer.Analyzer(mmm)
an.rhat_summary(bad_rhat_threshold=1.2)
an.predictive_accuracy()
an.summary_metrics()                    # ROI, mROI, CPIK, contribution, effectiveness
an.baseline_summary_metrics()
an.negative_baseline_probability()      # check this before believing any ROI
an.incremental_outcome(...)
an.roi(); an.marginal_roi(); an.cpik()
an.response_curves(spend_multipliers=np.linspace(0, 2, 20))
an.adstock_decay(); an.hill_curves()
an.optimal_freq()                       # RF channels only
an.expected_vs_actual_data(split_by_holdout_id=True)
```

`negative_baseline_probability()` bestaat omdat deze fout vaak voorkomt: een negatieve baseline
betekent dat het model leent van een onmogelijk tegenfeitelijk scenario om media te betalen, en elke
ROI daarna is opgeblazen.

**CPIK** (cost per incremental KPI) is de tegenhanger van ROI voor een KPI die geen omzet is: de juiste
hoofdmaat als de KPI aanmeldingen of polissen is.

```python
opt = optimizer.BudgetOptimizer(mmm)
res = opt.optimize(fixed_budget=True, budget=1_000_000,
                   spend_constraint_lower=0.3, spend_constraint_upper=0.3,
                   use_optimal_frequency=True)
res.output_optimization_summary("optimization.html", ".")

summarizer.Summarizer(mmm).output_model_results_summary("summary.html", ".")
```

Scenario's: `fixed_budget=True` (een vast budget herverdelen), `fixed_budget=False` met `target_roi`
of `target_mroi` (flexibel budget tot een rendementsdrempel). De tweede is de nuttigere vraag, en de
vraag die de meeste teams nooit stellen.

Visualizers: `ModelDiagnostics`, `ModelFit`, `MediaEffects`, `MediaSummary`, `ReachAndFrequency`:
elk maakt Altair-grafieken en de DataFrames erachter.

---

## 7. Meridian ↔ pymc-marketing

| Begrip | Meridian | pymc-marketing |
|---|---|---|
| Geo-panel | ingebouwd, gewogen naar bevolking | `dims=("geo",)` |
| Media-prior | ROI / mROI / bijdrage / coëfficiënt | coëfficiënt (`saturation_beta`) |
| Adstock | geometric, binomial | geometric, delayed, Weibull CDF/PDF, binomial |
| Saturation | Hill (helling vast op 1 voor betaalde media) | logistic, Hill, MM, tanh, root, log |
| Tijdseffecten | knots | Fourier, LinearTrend, HSGP |
| Reach & frequency | ingebouwd + optimale frequentie | niet gemodelleerd |
| Organische media | eigen plek | `channel_columns` + strikte rolindeling |
| Niet-media-behandelingen | eigen plek | `control_columns` |
| Kalibratie met experimenten | ROI-prior + `roi_calibration_period` | `add_lift_test_measurements` (likelihood) |
| Link-functie | alleen optelbaar | identity of log |
| Media vóór de periode | `n_media_times > n_times` | niet ondersteund |
| Eigen priors | vaste families van parameters | elke `Prior` op elke parameter |
| Backend | TensorFlow Probability | PyMC / PyTensor |

**Aandachtspunten bij overzetten.** Een delayed adstock heeft geen exacte tegenhanger in Meridian;
Fourier-seizoen heeft er helemaal geen; een model met log-link kan niet over. Verwacht andere getallen,
en stem af op de beslissing (welke kanalen groeien) in plaats van op de puntschattingen.

`mmm_ai.backends.get_backend("meridian").translate(spec, priors=...)` maakt de code en noemt elk
onderdeel van de spec dat Meridian niet kan uitdrukken.

---

## 8. Wat er vaak misgaat

| Symptoom | Oorzaak |
|---|---|
| Fit geweigerd vóór het samplen | De EDA-vangrail vond een ernstig probleem: lees `mmm.eda_outcomes` |
| De baseline slokt bijna alles op | `knots=None` op een geo-model; zet een expliciet aantal |
| ROI-posterior ≈ ROI-prior | Het kanaal is niet te onderscheiden (vlakke spend, collineariteit). Verbreed, of test |
| `negative_baseline_probability` is hoog | Ontbrekende verklarende factor; elke ROI is opgeblazen |
| Loader geeft fouten over de vorm | Het panel is niet rechthoekig, of de tijdassen van media en KPI kloppen niet met elkaar |
| ROI in KPI-eenheden, niet in geld | KPI die geen omzet is, zonder `revenue_per_kpi` |
| Een prijsvariabele krijgt een ROI | Hij is geladen als `media` in plaats van `non_media_treatments` |
| Frequentieadvies ontbreekt | Kanaal geladen als `media` in plaats van `reach`/`frequency` |
