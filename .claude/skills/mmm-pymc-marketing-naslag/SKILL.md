---
name: mmm-pymc-marketing-naslag
description: |
  Exacte API-naslag van pymc-marketing voor MMM-code, gecontroleerd tegen v1.1.0. Gebruik bij het schrijven of beoordelen van pymc-marketing-code, het controleren van signaturen van constructors, namen van methodes, return types, importpaden, of aanroepen voor grafieken, evaluatie en optimalisatie. Gebruik ook bij het overzetten van 0.x-code naar 1.x, het debuggen van een ImportError of AttributeError uit pymc-marketing, of het werken met inference data als DataTree in ArviZ 1.x.
---

# API-naslag pymc-marketing (gecontroleerd tegen v1.1.0)

> **mmm_ai:** geschreven voor een oudere versie (1.1.0). Deze repository gebruikt pymc-marketing `1.5.0` met PyMC `6.4.0`, ArviZ `1.3.0`, pymc-extras `0.16.0` (zie `requirements-lock.txt`). Controleer signaturen met `inspect.signature()` / `help()` in `.venv-mmm` voordat je op een voorbeeld hier vertrouwt.

**1.0 was een versie die oude code breekt.** Heb je deze library vóór augustus 2026 geleerd, dan klopt
het meeste wat je je herinnert over imports, inference data en budgetoptimalisatie niet meer. Lees §1
voordat je één regel schrijft.

Omgeving bij v1.1.0: Python >= 3.12, PyMC 6.2+, PyTensor 3.2+, ArviZ 1.2+, NumPy 2.x,
pymc-extras 0.14+.

---

## 1. Wat er in 1.0 veranderde (lees dit eerst)

| Onderwerp | 0.x | 1.x |
|---|---|---|
| Import | `from pymc_marketing.mmm.multidimensional import MMM` | `from pymc_marketing.mmm import MMM` |
| Oude klasse | `pymc_marketing.mmm.MMM` (oude, één dimensie) | **verwijderd** |
| Module `multidimensional` | de standaard | **verouderd doorgeefluik**, geeft `FutureWarning` |
| Inference data | `arviz.InferenceData` | `xarray.DataTree` |
| Wrapper voor de budgetoptimizer | `MultiDimensionalBudgetOptimizerWrapper` | `BudgetOptimizerWrapper`, of gewoon `mmm.budget_optimizer(...)` |
| Return van `allocate_budget` | tuple | `BudgetOptimizationResult` (opnieuw veranderd in 1.1) |
| `az.waic` | beschikbaar | **verwijderd uit ArviZ**: gebruik `az.loo` |
| `az.summary(hdi_prob=)` | `hdi_prob` | `ci_prob`; standaardinterval is ETI-89, kolommen `eti89_lb`/`eti89_ub` |
| Verouderde prior-module | `pymc_marketing.prior` | verwijderd: gebruik `pymc_extras.prior` |

```python
# CORRECT for 1.x
from pymc_marketing.mmm import MMM, GeometricAdstock, LogisticSaturation
from pymc_extras.prior import Prior

# WRONG — deprecated, warns, and will be removed
from pymc_marketing.mmm.multidimensional import MMM
```

---

## 2. Wat de package exporteert

`from pymc_marketing.mmm import ...`

**Kern**: `MMM`, `MMMBuilder`, `MMMPlotSuiteFacade`

**Adstock**: `GeometricAdstock`, `DelayedAdstock`, `WeibullCDFAdstock`,
`WeibullPDFAdstock`, `BinomialAdstock`, `NoAdstock`, `AdstockTransformation`

**Saturation**: `LogisticSaturation`, `InverseScaledLogisticSaturation`,
`HillSaturation`, `HillSaturationSigmoid`, `MichaelisMentenSaturation`,
`TanhSaturation`, `TanhSaturationBaselined`, `RootSaturation`, `LogSaturation`,
`NoSaturation`, `SaturationTransformation`

**Opbouw per kanaal**: `MediaTransformation`, `MediaConfig`, `MediaConfigList`

**Tijdsonderdelen**: `LinearTrend`, `YearlyFourier`, `MonthlyFourier`,
`WeeklyFourier`, `HSGP`, `HSGPPeriodic`, `SoftPlusHSGP`, `CovFunc`,
`PeriodicCovFunc`, `approx_hsgp_hyperparams`

**Schalen**: `Scaling`, `FixedScaling`, `DataDerivedScaling`, `VariableScaling`

**Effecten**: `MediaMuEffect`, `ControlMuEffect`, `DataVarMuEffect`

**Analyse**: `Incrementality`, `IncrementalitySpec`, `SensitivityAnalysis`,
`TimeSliceCrossValidator`, `TimeSliceCrossValidationResult`

**Optimalisatie**: `BudgetOptimizer`, `BudgetOptimizerWrapper`,
`BudgetOptimizationResult`, `OptimizationVariable`, `OptimizationVariables`

**Hulpmiddelen**: `merge_inference_data`, `merge_models_and_idata`,
`FancyLinearRegression`

Submodules die het kennen waard zijn: `causal`, `counterfactual`, `decomposition`, `events`,
`incrementality`, `lift_test`, `spend_reach`, `builders`, `summary`, `evaluation`,
`time_slice_cross_validation`.

---

## 3. De constructor van `MMM`

Alleen met trefwoorden. Elk argument hieronder is gecontroleerd tegen de signatuur van 1.1.0.

```python
MMM(
    *,
    date_column: str,                        # required
    channel_columns: list[str],              # required, min length 1
    adstock: AdstockTransformation,          # required
    saturation: SaturationTransformation,    # required
    target_column: str = "y",
    time_varying_intercept: bool | HSGPBase = False,
    time_varying_media: bool | HSGPBase = False,
    dims: tuple[str, ...] | None = None,     # TUPLE of extra panel dims
    scaling: Scaling | dict | None = None,
    model_config: dict | None = None,
    sampler_config: dict | None = None,
    control_columns: list[str] | None = None,
    yearly_seasonality: int | None = None,
    adstock_first: bool = True,
    dag: str | None = None,                  # DOT-format causal graph
    treatment_nodes: list[str] | None = None,
    outcome_node: str | None = None,
    link: Literal["identity", "log"] = "identity",
    cost_per_unit: pd.DataFrame | None = None,
)
```

Drie argumenten die mensen fout doen:

* **`dims` is een tuple.** `dims="geo"` loopt de tekst langs als `('g','e','o')`. Schrijf
  `dims=("geo",)`.
* **`link="log"`** schakelt over naar een vermenigvuldigend model met een LogNormal-likelihood.
  Onderdelen combineren dan op de log-schaal, dus één onderdeel heeft geen losse optelbare bijdrage:
  gebruik `compute_counterfactual_contributions_dataset()`, niet `channel_contribution * target_scale`.
* **`cost_per_unit`** zet kanaalinvoer die geen spend is (impressions, GRP's) om naar geld, zodat ROAS
  en de optimizer in valuta blijven. Een brede DataFrame met index `(date, *dims)`, met kanaalnamen als
  kolommen; ontbrekende kanalen krijgen standaard 1,0.

### Standaard `model_config`

```python
{
  "intercept":      Prior("Normal", mu=0, sigma=2, dims=()),
  "likelihood":     Prior("Normal", sigma=Prior("HalfNormal", sigma=2), dims="date"),
  "gamma_control":  Prior("Normal", mu=0, sigma=2, dims="control"),
  "gamma_fourier":  Prior("Laplace", mu=0, b=1, dims="fourier_mode"),
  "adstock_alpha":  Prior("Beta", alpha=1, beta=3, dims="channel"),
  "saturation_lam": Prior("Gamma", alpha=3, beta=1, dims="channel"),
  "saturation_beta":Prior("HalfNormal", sigma=2, dims="channel"),
}
```

`default_sampler_config` is `{}`.

---

## 4. Transformaties

### Adstock

```python
GeometricAdstock(
    l_max: int,                    # required, > 0
    normalize: bool = True,
    mode: ConvMode = ConvMode.After,
    priors: dict | None = None,
    prefix: str | None = None,
    parametrization: Literal["alpha", "halflife"] | None = None,
)
```

| Klasse | Parameters | Vorm | Gebruik voor |
|---|---|---|---|
| `GeometricAdstock` | `alpha` ~ Beta(1,3) | Gelijkmatig verval vanaf t=0 | Digitaal, search, social |
| `DelayedAdstock` | `alpha`, `theta` ~ HalfNormal(1) | Piek bij vertraging `theta`, dan verval | TV, print, direct mail, bioscoop |
| `WeibullCDFAdstock` | `lam`, `k` | Flexibele S-vormige opbouw | Als de vorm echt onbekend is |
| `WeibullPDFAdstock` | `lam` ~ Gamma(mu=2,σ=1), `k` ~ Gamma(mu=3,σ=1) | Flexibele piek en verval | Hetzelfde, met een uitgestelde piek |
| `BinomialAdstock` | `alpha` | Verval met begrensd bereik | Gelijk aan Meridian |
| `NoAdstock` | — | Direct, geen carryover | Prijs, distributie, acties |

**Halfwaardetijd als parameter (nieuw in 1.1)**: `parametrization="halflife"` herschrijft
`GeometricAdstock`/`DelayedAdstock` zo dat de gesamplede parameter de halfwaardetijd in periodes is in
plaats van een vervalsnelheid. Kies dit als een stakeholder de posterior moet lezen: "de helft van het
TV-effect is na 3,4 week weg" is een bewering die een marketeer kan aanvechten; `alpha=0.82` niet. Het
verband is `alpha = 0.5 ** (1 / halflife)`.

**`l_max` kiezen**: zet hem zo dat de afgekapte staart verwaarloosbaar is:
`l_max >= ceil(log(0.05) / log(alpha))` houdt 95% van de impuls. Te klein, en de vervalparameter wordt
omlaag getrokken, omdat het model de staart die het afkapte niet kan uitdrukken.

### Saturation

| Klasse | Parameters | Vorm |
|---|---|---|
| `LogisticSaturation` | `lam`, `beta` | `beta * (1 - exp(-lam*x))`, hol vanaf nul |
| `InverseScaledLogisticSaturation` | `lam`, `beta` | Dezelfde curve, `lam` is het **punt van halve verzadiging**: veel makkelijker om een prior op te zetten |
| `HillSaturation` | `slope`, `kappa`, `beta` | S-curve; `slope > 1` geeft een drempel |
| `HillSaturationSigmoid` | `sigma`, `beta`, `lam` | Sigmoïde vorm |
| `MichaelisMentenSaturation` | `alpha`, `lam` | `alpha*x/(lam+x)`; `alpha` = asymptoot |
| `TanhSaturationBaselined` | `x0`, `gain`, `r`, `beta` | Verankerd aan een referentiespend |
| `RootSaturation` | `alpha`, `beta` | Machtscurve |
| `LogSaturation` | `beta` | `beta*log(1+x)`, verzadigt nooit helemaal |
| `NoSaturation` | — | Lineair |

Hol vanaf nul (Logistic, Michaelis-Menten) zegt dat de eerste euro het meest oplevert. S-vormig (Hill
met `slope > 1`) zegt dat er een minimale werkzame dosis is waaronder niets gebeurt. Dat bestaat echt
bij media met breed bereik, maar het is heel moeilijk aan te wijzen zonder spend bij nul: kies Hill
niet om de flexibiliteit, kies het omdat je data in het drempelgebied hebt.

### Transformaties per kanaal

`MMM(adstock=..., saturation=...)` past **één** paar toe op elk kanaal. Voor echt ander gedrag per
kanaal:

```python
from pymc_marketing.mmm import (
    MediaTransformation, MediaConfig, MediaConfigList,
    GeometricAdstock, DelayedAdstock, LogisticSaturation,
)

online = MediaTransformation(
    adstock=GeometricAdstock(l_max=6), saturation=LogisticSaturation(),
    adstock_first=True, dims="channel",
)
offline = MediaTransformation(
    adstock=DelayedAdstock(l_max=16), saturation=LogisticSaturation(),
    adstock_first=True, dims="channel",
)
media = MediaConfigList([
    MediaConfig(name="online",  columns=["sem", "social"], media_transformation=online),
    MediaConfig(name="offline", columns=["tv", "ooh"],     media_transformation=offline),
])
```

Dit verandert de namen van variabelen (ze krijgen de `name` van de config als voorvoegsel), dus
hulpfuncties die op `adstock_alpha` zoeken moeten worden aangepast. Weeg dat af tegen één gedeelde
`l_max` op de grootste behoefte: dat kost rekentijd, maar geen juistheid.

---

## 5. Fitten

```python
mmm.build_model(X, y)                      # explicit build, needed before lift tests
mmm.sample_prior_predictive(X=X, y=y, samples=500, extend_idata=True, combined=True)

idata = mmm.fit(
    X, y,
    method="mcmc",            # mcmc | map | demz | advi | fullrank_advi
    progressbar=None,
    random_seed=42,
    sample_kwargs=None,       # variational methods only
    draws=2000, tune=3000, chains=4, target_accept=0.95,   # -> pm.sample
)                              # returns xr.DataTree
```

* `X` moet de datumkolom bevatten, elke kanaalkolom, elke controlkolom, en één categorische kolom per
  item in `dims`.
* **`y` moet een Series zijn met precies de naam `target_column`.** Klopt dat niet, dan faalt het diep
  in de modelbouw met een onbehulpzame fout.
* `method="map"` geeft in seconden een puntschatting: nuttig om de pijplijn snel te testen, nutteloos
  voor een beslissing, omdat er geen onzekerheid in zit.
* `approximate_fit(...)` bestaat voor variationeel fitten op grote panels.

### Posterior predictive

```python
pp = mmm.sample_posterior_predictive(
    X, extend_idata=True, combined=True,
    include_last_observations=False,   # True to carry adstock into a forecast window
    clone_model=True,
)
# -> xr.Dataset, var named after target_column, dims (date, sample)
```

**De teruggegeven waarden zijn genormaliseerd.** Vermenigvuldig met `target_scale` voordat je een maat
berekent of een grafiek laat zien:

```python
scale = float(mmm.get_scales_as_xarray()["target_scale"])
y_hat = pp["y"] * scale
```

### Indeling van de inference data (`xr.DataTree`)

Groepen na een volledige run: `posterior`, `posterior_predictive`, `prior`, `prior_predictive`,
`sample_stats`, `observed_data`, `constant_data`, `fit_data`.

Posterior-variabelen in een standaardfit:
`adstock_alpha`, `saturation_lam`, `saturation_beta`, `intercept_contribution`,
`channel_contribution`, `fourier_contribution`, `yearly_seasonality_contribution`,
`gamma_fourier`, `y_sigma`, `total_media_contribution_original_scale`.

`constant_data`: `channel_data`, `channel_scale`, `target_data`, `target_scale`, `dayofyear`.

Let op de namen: het is `intercept_contribution`, niet `intercept`, en de sigma van de likelihood heet
`<target>_sigma`.

```python
idata["posterior"]["channel_contribution"]     # dims (chain, draw, date, channel), normalised
list(idata.children)                            # group names
```

### Opslaan

```python
mmm.save("model.nc")          # needs h5netcdf or netCDF4 installed
mmm2 = MMM.load("model.nc")
```

`DataTree.to_netcdf` heeft zonder een van die packages geen schrijver, en de fout verschijnt pas bij het
opslaan: na het samplen waarvoor je net hebt betaald. Installeer het vooraf.

---

## 6. Kalibreren met experimenten

De waardevolste API van de library. Bouw eerst het model.

```python
mmm.build_model(X, y)
df_lift = pd.DataFrame([
    # one row per measured lift; add a column per entry in mmm.dims
    {"channel": "tv", "x": 0.0, "delta_x": 60_000.0, "delta_y": 1_500.0, "sigma": 400.0},
])
mmm.add_lift_test_measurements(df_lift, dist=pmd.Gamma, name="lift_measurements")
```

Het legt `saturation(x + delta_x) - saturation(x)` vast op de gemeten `delta_y` met onzekerheid
`sigma`: het pint de responscurve vast op een punt dat iemand echt heeft gemeten. Roep het vaker aan en
geef elke keer een andere `name` mee.

Kalibreren op ROAS of kosten per target:

```python
mmm.add_cost_per_target_calibration(
    data=spend_frame,                 # X-like, channel values in spend units
    calibration_data=pd.DataFrame([
        {"channel": "tv", "cost_per_target": 42.0, "sigma": 8.0},
    ]),
    target_column="cost_per_target",
    target_per_cost=False,            # True calibrates contribution/spend (ROAS)
)
```

Gebeurtenissen:

```python
mmm.add_events(df_events, prefix="promo", effect=EventEffect(...))
```

Hulpfuncties in `pymc_marketing.mmm.lift_test`: `scale_lift_measurements`,
`scale_channel_lift_measurements`, `assert_monotonic`, `exact_row_indices`,
`add_saturation_observations`.

---

## 7. Toewijzing (attribution)

### Incrementaliteit (voorkeur)

```python
incr = mmm.incrementality                          # an Incrementality instance
roas = incr.contribution_over_spend(frequency="quarterly")   # ROAS
cac  = incr.spend_over_contribution(frequency="monthly")     # CPA / CAC
mroi = incr.marginal_contribution_over_spend(frequency="quarterly")
inc  = incr.compute_incremental_contribution(frequency="monthly", include_carryover=True)
joint = incr.compute_joint_incremental_contribution(frequency="quarterly")
```

Elk accepteert `start_date`, `end_date`, `include_carryover`, `num_samples` en geeft een xarray-object
met de volledige posterior, dus je krijgt intervallen in plaats van een punt.

Dit is tegenfeitelijk: het draait het model opnieuw met aangepaste spend en neemt het verschil, dus het
houdt rekening met de link-functie en telt carryover mee die buiten het venster valt. `channel_contribution`
delen door spend doet geen van beide, en bij een log-link is het gewoon fout.

### Directe bijdragen

```python
scale = float(mmm.get_scales_as_xarray()["target_scale"])
contrib = mmm.idata["posterior"]["channel_contribution"] * scale       # identity link only

df = mmm.compute_mean_contributions_over_time(central_tendency="median")
ds = mmm.compute_counterfactual_contributions_dataset()                # link-aware, any link
mmm.add_original_scale_contribution_variable(var=["channel_contribution", "y"])
```

Bij een **log-link** geeft `add_original_scale_contribution_variable` op een onderdeel
`exp(component) * target_scale`: een vermenigvuldigingsfactor, geen optelbare bijdrage. Gebruik in
plaats daarvan `compute_counterfactual_contributions_dataset()`, en verwacht dat tegenfeitelijke
bijdragen per onderdeel optellen tot *meer* dan het totaal, omdat wisselwerkingen worden geteld door
elk onderdeel dat eraan meedoet.

### Samenvattingen

`mmm.summary` is een kant-en-klare `MMMSummaryFactory`: je hoeft geen wrapper te bouwen.

```python
mmm.summary.contributions()          mmm.summary.roas()
mmm.summary.channel_share_hdi()      mmm.summary.total_contribution()
mmm.summary.channel_spend()          mmm.summary.waterfall()
mmm.summary.saturation_curves()      mmm.summary.adstock_curves()
mmm.summary.residuals_over_time()    mmm.summary.residuals_distribution()
mmm.summary.prior_vs_posterior()     mmm.summary.posterior_predictive()
mmm.summary.change_over_time()       mmm.summary.sensitivity_analysis()
mmm.table()                          # rich console table
```

`MMMSummaryFactory(data, model=None, hdi_probs=(0.94,), output_format="pandas")`;
`MMMIDataWrapper` staat nu in `pymc_marketing.data.idata.mmm_wrapper`.

---

## 8. Responscurves en gevoeligheid

```python
curve = mmm.sample_saturation_curve(
    max_value=1.0,            # in SCALED space; original_max / channel_scale.mean()
    num_points=100,
    num_samples=500,
    original_scale=True,      # y in target units; x stays scaled
    random_state=42,
)
ads = mmm.sample_adstock_curve(amount=1.0)

mmm.sensitivity.run_sweep(
    "channel_data",
    sweep_values=np.linspace(0, 1.5, 12),
    var_names="channel_contribution",
    sweep_type="multiplicative",       # multiplicative | additive | absolute
)
mmm.plot.sensitivity_analysis()

mmm.effective_carryover_lags()   # l_max plus any extra carryover declared by effects
```

---

## 9. Budget optimaliseren

```python
opt = mmm.budget_optimizer("2026-01-05", "2026-03-30")   # builds the optimisation model
result = opt.allocate_budget(
    total_budget=1_000_000,
    budget_bounds={"tv": (100_000, 400_000), "sem": (50_000, 200_000)},
    x0=None,
    minimize_kwargs=None,
    return_if_fail=False,
)   # -> BudgetOptimizationResult (changed in 1.1; older code expected a tuple)
```

`mmm.budget_optimizer(start, end)` berekent `num_periods` en haalt `adstock_periods` uit de gefitte
adstock, zodat het effect dat binnenkomt en doorloopt goed gaat. `BudgetOptimizer` zelf aanmaken
betekent dat je dat zelf goed moet doen.

Direct aanmaken, als je eigen doelfuncties nodig hebt:

```python
BudgetOptimizer(
    num_periods=13, model=pm_model, idata=idata,
    adstock_periods=8, carry_in_periods=0,
    response_variable="total_media_contribution_original_scale",
    utility_function=...,
)
opt.set_constraints([...])
```

Optimaliseren over een venster dat korter is dan de carryover onderschat elk kanaal met een lange
staart: de doelfunctie telt alleen de respons die binnen het venster valt.
`effective_carryover_lags()` vertelt je hoe breed het venster moet zijn.

---

## 10. Validatie

```python
from pymc_marketing.mmm import TimeSliceCrossValidator

cv = TimeSliceCrossValidator(
    n_init=80, forecast_horizon=13, date_column="date", step_size=13,
    sampler_config={"draws": 1000, "tune": 1500, "chains": 4, "target_accept": 0.95},
)

class Builder:                       # must satisfy the MMMBuilder protocol
    def build_model(self, X, y):
        return make_mmm()

n_folds = cv.get_n_splits(X, y)
combined = cv.run(X, y, mmm=Builder())
mmm.plot.cv_predictions(); mmm.plot.cv_crps(); mmm.plot.param_stability()
```

```python
from pymc_marketing.mmm.evaluation import (
    compute_summary_metrics, calculate_metric_distributions, summarize_metric_distributions,
)
metrics = compute_summary_metrics(y_true, y_pred_samples)   # per-draw, then summarised
```

---

## 11. ArviZ 1.x

```python
import arviz as az

az.summary(idata, var_names=["adstock_alpha"], ci_prob=0.89)
# columns: mean, sd, eti89_lb, eti89_ub, ess_bulk, ess_tail, r_hat, mcse_mean, mcse_sd

az.loo(idata)          # az.waic no longer exists
az.compare({"a": idata_a, "b": idata_b})
az.bfmi(idata); az.ess(idata); az.rhat(idata); az.hdi(idata); az.eti(idata)
az.plot_trace(...); az.plot_energy(...)
az.from_netcdf(path); az.from_zarr(path)
```

`az.summary` geeft standaard ETI-89, geen HDI-3%/97%. `hdi_prob=` heet nu `ci_prob=`.
`arviz.InferenceData` bestaat niet meer; groepen zijn kinderen van een `DataTree`:

```python
posterior = idata["posterior"].to_dataset()
"prior" in idata.children
```

---

## 12. Andere onderdelen

```python
from pymc_marketing.mmm import LinearTrend, YearlyFourier, Scaling, FixedScaling, DataDerivedScaling

LinearTrend(n_changepoints=10, include_intercept=False, dims=None, priors=None, prefix="")
YearlyFourier(n_order=6, prior=Prior("Laplace", mu=0, b=1))

# Fixed scaling keeps a production refresh comparable to the previous one:
# with data-derived scaling, a new peak silently rescales every prior.
Scaling(target=FixedScaling(dims=(), value=50_000.0),
        channel=DataDerivedScaling(method="max", dims=()))
```

**Modeldefinitie in YAML**: `pymc_marketing.mmm.builders`:

```python
from pymc_marketing.mmm.builders import build_mmm_from_yaml, MMMYamlConfig
mmm = build_mmm_from_yaml("model.yaml", X=X, y=y)
# keys: model, effects, extra_vars, data, original_scale_vars, idata_path
```

**R2D2-prior voor de verdeling van variantie**: `pymc_marketing.r2d2`:

```python
from pymc_marketing.r2d2 import R2D2
r2d2 = R2D2(
    r2=Prior("Beta", mu=0.8, sigma=0.2),
    total_sigma=Prior("LogNormal", mu=np.log(y.std()), sigma=0.1),
    dims={"channel": "channel", "control": "control"},
)
```

In plaats van elke coëfficiënt-prior los te zetten en te hopen dat de verdeling die eruit volgt zinnig
is, legt R2D2 de totale verklaarde variantie vast en verdeelt die met een Dirichlet over de onderdelen.
Dat is de directe manier om "media horen ongeveer een vijfde van de variatie te verklaren" vast te
leggen. Elke covariaat die je gedekt wilt hebben, moet in `dims` staan.

**Oorzakelijke identificatie**:

```python
mmm = MMM(..., dag="digraph {tv -> sales; price -> sales; price -> tv;}",
          treatment_nodes=["tv"], outcome_node="sales")
```

Vereist de extra `dag` (`dowhy`, `networkx`, `pygraphviz`). `pymc_marketing.mmm.causal` biedt ook
`BuildModelFromDAG`, `CausalGraphModel` en `TBFPC` (oorzakelijke ontdekking met Bayes-factoren, gericht
op een target).

---

## 13. Grafieken

`mmm.plot.*` (matplotlib), `mmm.plot_interactive.*` (Plotly), `mmm.plot_suite`.

```
posterior_predictive           prior_predictive            prior_vs_posterior
posterior_distribution         channel_parameter           waterfall_components_decomposition
contributions_over_time        channel_contribution_share_hdi
residuals_over_time            residuals_posterior_distribution
saturation_curves              saturation_curves_scatter   saturation_scatterplot
marginal_curve                 uplift_curve
cv_crps                        cv_predictions              param_stability
budget_allocation              allocated_contribution_by_channel_over_time
sensitivity_analysis
```

---

## 14. Fouten en hun oorzaken

| Symptoom | Oorzaak |
|---|---|
| `ImportError: cannot import name 'MMM' from 'pymc_marketing.mmm.multidimensional'` | Het pad in 1.x is `pymc_marketing.mmm` |
| `AttributeError: module 'arviz' has no attribute 'waic'` | Verwijderd in ArviZ 1.x; gebruik `az.loo` |
| `DataTree.__init__() got an unexpected keyword argument 'posterior'` | Gebruik `xr.DataTree.from_dict({...})` |
| `ValueError: cannot write NetCDF files ... none of the suitable backend libraries` | `pip install h5netcdf` |
| Maten zien er onmogelijk goed/slecht uit | De posterior predictive is genormaliseerd; vermenigvuldig met `target_scale` |
| Model bouwt maar `y` geeft fouten | `y.name` moet gelijk zijn aan `target_column` |
| `dims` doet vreemd, coördinaten lijken losse letters | `dims` was een tekst; het moet een tuple zijn |
| Bijdragen tellen bij `link="log"` niet op tot de target | Verwacht: gebruik `compute_counterfactual_contributions_dataset()` |
| Optimizer onderschat kanalen met lange carryover | Venster korter dan `effective_carryover_lags()` |

---

## De library mmm_ai

Staat in `lib/mmm_ai/`. Installeren: `pip install -e ".[pymc]"`.

| Module | Ingang | Doel |
|---|---|---|
| `spec` | `load_spec`, `MMMSpec` | Projectdefinitie los van het framework |
| `data_audit` | `run_audit(spec, base)` | Afspraken → vorm → integriteit → onderscheidbaarheid → signaal → betekenis |
| `data_prep` | `prepare_dataset(spec, df)` | Samenvoegen, volledige kalender, expliciet invullen, kalenderkenmerken |
| `controls_engine` | `recommend_controls(spec, audit, base)` | Voorstellen voor externe factoren |
| `prior_engine` | `recommend_priors(spec, audit, base)` | Priors uit halfwaardetijden, ROI-priors, opbouw |
| `backends` | `get_backend(framework)` | pymc-marketing (uitvoerbaar), Meridian / Robyn (code maken) |
| `model_factory` | `compile_spec(spec, priors)` | Spec → framework, met melding van wat niet kan |
| `fit_runner` | `run_fit(spec, priors, ...)` | Prior PC → kalibreren → fit → posterior PC → opslaan |
| `diagnostics` | `run_diagnostics(run_id, ...)`, `decompose(idata)` | Convergence, baseline, contraction, aannemelijkheid |
| `iter_loop` | `run_tournament(...)` | Toernooi van varianten en verfijning |
| `reports.*` | `generate_*_report(...)` | CMO / CFO / MOps / DS |

Werkmap: `./mmm-workspace/`: `spec.yaml`, `audit/`, `controls/`, `priors/`, `runs/<id>/`,
`leaderboard.json`, `reports/`.
