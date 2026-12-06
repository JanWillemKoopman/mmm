---
name: mmm-modelopbouw
description: |
  Een MMM bouwen met pymc-marketing 1.x: de architectuur van het model, de keuze van adstock en saturation, het vastleggen van priors, likelihood en link-functie, seizoen en trend, paneldimensies, en de aanpak van het fitten. Gebruik bij het bouwen van een nieuw model, het kiezen van transformaties, het schrijven van model_config, het zetten van priors vanuit kennis over kanalen, de keuze tussen een optelbare en een vermenigvuldigende opbouw, of het ontwerpen van de volgorde van prior predictive tot fit.
---

# Een MMM bouwen met pymc-marketing 1.x

Geschreven voor pymc-marketing >= 1.0, waarin `from pymc_marketing.mmm import MMM` de juiste import is,
`idata` een `xarray.DataTree` is, en de oude MMM-klasse uit 0.x niet meer bestaat. (Deze repository
gebruikt 1.5.0; zie `requirements-lock.txt`.) Zie `mmm-pymc-marketing-naslag` voor de exacte
signaturen.

Het model is een reeks beslissingen, en elke beslissing is een bewering over hoe marketing werkt. Deze
skill gaat over die beweringen bewust doen.

---

## 1. De opbouw

```
target = baseline + Σ_channels beta_c · saturation(adstock(x_c)) + noise
baseline = intercept + trend + seasonality + controls + non-media treatments
```

(Target = baseline + per kanaal beta × saturation(adstock(spend)) + ruis.)

Vier beslissingen bepalen alles wat volgt:

1. **Wat als media meedoet** en wat als baseline: zie `mmm-kanaaltypen`.
2. **Hoe flexibel de baseline is**: zie `mmm-basislijn-en-trend`. Dit is de grootste knop voor het
   media-aandeel.
3. **De vorm van de mediarespons**: adstock en saturation, hieronder.
4. **Hoeveel de priors beperken**: hieronder, en `mmm-testen-en-kalibreren`.

---

## 2. Constructor

```python
from pymc_marketing.mmm import MMM, GeometricAdstock, LogisticSaturation

mmm = MMM(
    date_column="date",
    channel_columns=["tv_grps", "sem_spend", "social_spend"],
    target_column="revenue",
    adstock=GeometricAdstock(l_max=12),
    saturation=LogisticSaturation(),
    control_columns=["price_index", "acv", "is_holiday"],
    yearly_seasonality=6,
    adstock_first=True,
    dims=("geo",),                # TUPLE — a bare string iterates into characters
    link="identity",              # "log" for a multiplicative model
    model_config=model_config,
)
```

Eisen die onbehulpzaam falen als je ze mist:

* `y` moet een Series zijn met precies de naam `target_column`.
* `X` moet de datumkolom bevatten, elk kanaal, elke control, en één categorische kolom per item in
  `dims`.
* Paneldata moet rechthoekig zijn: elke cel (geo, datum) aanwezig.
* Target en kanalen worden intern geschaald op het maximum; **controls niet**. Standaardiseer controls
  zelf, anders betekent de standaardprior `gamma_control` iets wat je niet bedoelde.

---

## 3. Adstock

Carryover hoort bij hoe de reclame wordt bekeken. Media die aandacht kopen hebben een lange staart;
media die op intentie inkopen niet.

| Klasse | Vorm | Gebruik voor |
|---|---|---|
| `GeometricAdstock` | Gelijkmatig verval vanaf t=0 | Digitaal, search, social: effect begint direct |
| `DelayedAdstock` | Piek bij vertraging `theta`, dan verval | TV, print, direct mail, bioscoop: de respons bouwt op na blootstelling |
| `WeibullCDFAdstock` / `WeibullPDFAdstock` | Flexibele opbouw / piek en verval | Als de vorm echt onbekend is en je de data hebt om hem aan te wijzen |
| `BinomialAdstock` | Verval met begrensd bereik | Gelijk aan Meridian |
| `NoAdstock` | Direct | Prijs, distributie, acties |

**Leg carryover vast als halfwaardetijd, niet als vervalsnelheid.** "De helft van het TV-effect is na
3,5 week weg" is een bewering die een marketeer kan aanvechten; `alpha = 0.82` niet. Het is hetzelfde
getal: `alpha = 0.5 ** (1/halflife)`. pymc-marketing 1.1 ondersteunt `parametrization="halflife"` op
`GeometricAdstock` en `DelayedAdstock`, waarmee de halfwaardetijd direct in de posterior staat.

Startpunten per week: search 0,3–0,5, social 1,5–2, video 2,5–3, TV 3,5, buitenreclame 4.

**`l_max` moet ruim genoeg zijn.** Houd ~95% van de impuls:
`l_max >= ceil(log(0.05) / log(alpha))`. Te vroeg afkappen trekt de schatting van het verval omlaag,
omdat het model de staart die het afkapte niet kan uitdrukken. Voor TV met halfwaardetijd 3,5 betekent
dat een `l_max` rond 16, niet 8.

**Eén adstock voor alle kanalen, of meerdere?** `MMM(adstock=...)` past er één toe op elk kanaal.
`MediaConfigList` staat transformaties per kanaal toe maar hernoemt de variabelen (ze krijgen de
naam van de config als voorvoegsel), en dat breekt hulpfuncties die op `adstock_alpha` zoeken. De
praktische standaard is één soort adstock met `l_max` op de grootste behoefte: kanalen met korte
carryover betalen wat rekentijd, en van geen enkel kanaal wordt de staart afgekapt.

---

## 4. Saturation

Saturation hoort bij het bereikbare publiek. Brand search verzadigt bijna meteen; landelijke video
verzadigt binnen realistische budgetten nauwelijks.

| Klasse | Vorm | Opmerkingen |
|---|---|---|
| `LogisticSaturation` | `beta(1 - e^{-lam·x})`, hol vanaf nul | Standaard. `lam` is de steilheid in geschaalde ruimte |
| `InverseScaledLogisticSaturation` | Dezelfde curve | `lam` is het **punt van halve verzadiging**: veel makkelijker om een prior op te zetten |
| `HillSaturation` | S-curve, `slope > 1` geeft een drempel | Alleen als je data bij lage spend hebt |
| `MichaelisMentenSaturation` | `alpha·x/(lam+x)` | `alpha` is de asymptoot: goed te duiden |
| `TanhSaturationBaselined` | Verankerd aan een referentiespend | Nuttig voor continuïteit bij brownfield |
| `LogSaturation` | `beta·log(1+x)` | Verzadigt nooit helemaal |
| `NoSaturation` | Lineair | Echt lineair bereik |

**Hol of S-vormig is een inhoudelijke bewering.** Hol zegt dat de eerste euro het meest oplevert.
S-vormig zegt dat er een minimale werkzame dosis is waaronder niets gebeurt. Drempeleffecten bestaan
echt bij media met breed bereik, maar ze zijn alleen aan te wijzen als de data spend in dat
drempelgebied bevat. Hill kiezen om de flexibiliteit, zonder waarnemingen bij lage spend, betekent dat
de prior bepaalt waar de drempel ligt, en de budgetoptimizer neemt dat serieus.

**`lam` in geschaalde ruimte.** Kanalen zijn geschaald op het maximum, dus `x` loopt ruwweg van 0 tot
1, en `lam ≈ 3` betekent ~95% van het maximale effect bij de hoogste historische spend van het kanaal;
`lam ≈ 1` betekent op die piek nog bijna lineair. Kies liever `InverseScaledLogisticSaturation` als je
hier direct over wilt redeneren.

**Curves buiten het waargenomen bereik zijn extrapolatie.** De optimizer verkent spendniveaus die je
nooit hebt gedraaid; de curve is daar de vorm van de prior, geen bevinding. Begrens de optimizer, en
zeg in het rapport waar de data ophoudt.

---

## 5. Priors

### Eerst de halfwaardetijd, dan de verdeling

```python
import numpy as np
from pymc_extras.prior import Prior
from mmm_ai.utils.channel_classifier import halflife_to_alpha, suggested_l_max
from mmm_ai.utils.moment_match import beta_moment_match, gamma_moment_match

halflives = {"tv_grps": 3.5, "sem_spend": 0.5, "social_spend": 1.5}
alpha_mu = np.array([halflife_to_alpha(h) for h in halflives.values()])
alpha_sd = np.array([0.10, 0.10, 0.13])
a, b = zip(*[beta_moment_match(m, s) for m, s in zip(alpha_mu, alpha_sd)])
```

### De prior op de intercept is een prior over media

In geschaalde ruimte loopt de target ruwweg van 0 tot 1. Een intercept-prior rond 1,0 vertelt het
model dat de baseline alles verklaart en media niets; rond 0 zegt hij het omgekeerde. Geen van beide
is neutraal.

```python
expected_media_share = 0.25
"intercept": Prior("Normal", mu=1 - expected_media_share, sigma=0.3)
```

Of leg de verdeling van de variantie direct vast met een R2D2-prior (`pymc_marketing.r2d2.R2D2`), die
de totale verklaarde variantie via een Dirichlet over de onderdelen verdeelt, in plaats van te hopen
dat losse priors op coëfficiënten samen iets zinnigs opleveren. Elke covariaat die je gedekt wilt
hebben, moet in de `dims` ervan staan.

### Sigma naar spendaandeel voor `saturation_beta`

Een kanaal dat 2% van de media inkoopt, kan de target niet aannemelijk net zoveel bewegen als een
kanaal met 40%. De breedte van de prior schalen naar het spendaandeel legt dat vast zonder een
effectgrootte te beweren:

```python
shares = np.array([X[c].sum() for c in channels]); shares = shares / shares.sum()
"saturation_beta": Prior("HalfNormal", sigma=np.maximum(shares, 0.02), dims="channel")
```

### Verbreed waar de data geen zekerheid kan dragen

| Situatie | Actie |
|---|---|
| >30% periodes zonder spend | verbreed met ~1,5x |
| Minder dan 104 periodes | verbreed met ~1,3x |
| Altijd aan of vlakke spend (CV < 0,15) | verbreed met ~1,4x, en zeg dat de posterior de prior weerspiegelt |
| Kanaal met een experiment | aanscherpen, of beter: voeg de lift test toe als voorwaarde |

Een strakke prior op een kanaal dat niet aan te wijzen is, is geen modelkeuze maar een manier om een
aanname als bevinding te presenteren.

### Volledige `model_config`

```python
model_config = {
    "adstock_alpha":  Prior("Beta", alpha=np.array(a), beta=np.array(b), dims="channel"),
    "saturation_lam": Prior("Gamma", alpha=lam_a, beta=lam_b, dims="channel"),
    "saturation_beta":Prior("HalfNormal", sigma=shares, dims="channel"),
    "intercept":      Prior("Normal", mu=0.75, sigma=0.3),
    "gamma_control":  Prior("Normal", mu=0, sigma=0.5, dims="control"),
    "gamma_fourier":  Prior("Laplace", mu=0, b=0.3, dims="fourier_mode"),
    "likelihood":     Prior("StudentT", nu=5, sigma=Prior("HalfNormal", sigma=0.5)),
}
```

`mmm_ai.prior_engine.recommend_priors(spec)` maakt dit allemaal uit de spec plus de eigenschappen van
de data zelf, en schrijft een auditrapport dat elke waarde uitlegt.

---

## 6. Likelihood en link

| Likelihood | Wanneer |
|---|---|
| `Normal` | Schone data, geen pieken |
| `StudentT(nu=5)` | **Standaard.** Bestand tegen actiepieken en datafouten |
| `StudentT(nu=3)` | Heel zware staarten |
| `LogNormal` | Met `link="log"` |

Een lagere `nu` betekent zwaardere staarten en meer ruimte voor uitschieters. Robuust zijn is beter dan
de afwijkende weken verwijderen, wat het model naar het gewone trekt.

**Link-functie.** `link="identity"` is optelbaar: de onderdelen tellen op tot de target, en de bijdrage
van elk kanaal is `beta · saturation(adstock(x))`. `link="log"` is vermenigvuldigend: onderdelen
combineren op de log-schaal, wat past bij hoe prijs en media vaak samenwerken (media hebben meer
effect als de prijs scherp is).

De prijs van de log-link is dat één onderdeel geen losse optelbare bijdrage heeft. Gebruik
`compute_counterfactual_contributions_dataset()` voor de decompositie, en verwacht dat de
tegenfeitelijke bijdragen per onderdeel optellen tot *meer* dan het totaal: wisselwerkingen worden
geteld door elk onderdeel dat meedoet. Zeg dat in het rapport, in plaats van een lezer te laten denken
dat de decompositie kapot is.

---

## 7. Seizoen, trend en paneldimensies

```python
mmm = MMM(..., yearly_seasonality=6, time_varying_intercept=False, dims=("geo",))
```

* `yearly_seasonality=n` voegt `2n` Fourier-parameters toe. Weekdata: 4–8. Meer termen passen
  scherpere vormen en slokken meer variatie op die media hadden kunnen verklaren.
* Benoemde gebeurtenissen (kerst, Black Friday, ramadan) horen in `control_columns` als expliciete
  vlaggen, niet in de Fourier-orde. Het zijn sprongen, en precies dan lopen campagnes.
* `time_varying_intercept=True` (HSGP) geeft een vloeiend variërende baseline. Heeft 104+ periodes
  nodig, en de lengthscale moet **grover zijn dan het flightingpatroon van je media**, anders slokt de
  baseline de campagnes op.
* `LinearTrend(n_changepoints=k)` als optelbaar effect is de middenweg tussen een vaste intercept en een
  volledige HSGP.
* `dims=("geo",)` maakt elke parameter specifiek per geo, met gedeeltelijke pooling. Vereist een
  rechthoekig panel. Zie `mmm-regiomodel`.

Fit het model met en zonder de flexibele baseline en vergelijk het media-aandeel. Beweegt het een
derde, dan is je conclusie een modelkeuze en moet het rapport dat zeggen.

---

## 8. Volgorde van het fitten

```python
# 1. Build the graph explicitly — needed before priors or constraints.
mmm.build_model(X, y)

# 2. Prior predictive BEFORE seeing the answer. Afterwards you cannot un-see it.
prior = mmm.sample_prior_predictive(X=X, y=y, samples=500, extend_idata=True)
```

Controleer drie dingen: dekt de 90%-band het waargenomen bereik (onder ~80% dekking sluiten de priors
uit wat er gebeurde); is de band zinnig breed (10x het databereik betekent vage priors en traag
samplen); en is het media-aandeel dat eruit volgt aannemelijk (zeggen de priors dat media 90% van de
verkoop maken, dan is de intercept-prior fout, niet de kanaalpriors).

```python
# 3. Calibrate. This is what separates an MMM you can act on from a curve fit.
mmm.add_lift_test_measurements(df_lift_test)

# 4. Fit.
mmm.fit(X, y, draws=2000, tune=3000, chains=4, target_accept=0.95, random_seed=42)

# 5. Posterior predictive — returns NORMALISED values.
pp = mmm.sample_posterior_predictive(X, extend_idata=True)
scale = float(mmm.get_scales_as_xarray()["target_scale"])
y_hat = pp["revenue"] * scale
```

**Instellingen van de sampler.** Begin bij `target_accept=0.9`; verhoog naar 0,95–0,99 alleen als
reactie op divergences. Standaard op het maximum zetten koopt traag samplen en verbergt het probleem in
de geometrie dat de divergences veroorzaakte. `draws=1000, tune=1500` is prima om te verkennen;
`draws=2000, tune=3000, chains=4` voor een model dat budget gaat verschuiven.

**Opslaan.** `mmm.save("model.nc")` heeft `h5netcdf` of `netCDF4` nodig, en de fout verschijnt pas
nadat je voor het samplen hebt betaald. Installeer het vooraf.

---

## 9. Kanalen samenvoegen

**Voeg samen als de data ze niet kan scheiden.** Een onderlinge correlatie boven ~0,8 of een VIF boven
~10 betekent dat elke verdeling die het model meldt de mening van de prior is. Eén eerlijk getal melden
is beter dan twee verzonnen.

**Splits als de helften zich anders gedragen en anders worden ingezet.** Brand tegenover generieke
search is in de meeste accounts de waardevolste splitsing; prospecting tegenover retargeting de
tweede.

**Tel het parameterbudget.** Elk kanaal kost ~3 parameters zonder nieuwe waarnemingen. 104 weken en 10
kanalen is ruwweg 3 waarnemingen per parameter, en dan doen de priors het meeste werk.
`mmm_ai.data_audit` meldt deze verhouding uitdrukkelijk.

**Geen kringredeneringen.** Neem geen SEM-spend op in een model waarvan de target zoekvolume is:
zoekvolume drijft SEM-impressies, niet andersom. Zie `mmm-oorzaak-en-gevolg`.

---

## 10. Bouwvolgorde

```
1.  Roles for every column        -> mmm-kanaaltypen
2.  DAG and control set           -> mmm-oorzaak-en-gevolg
3.  Baseline specification        -> mmm-basislijn-en-trend
4.  Adstock / saturation / l_max  -> this skill
5.  Priors, in interpretable units-> this skill + prior_engine
6.  Prior predictive check        -> gate before fitting
7.  Lift-test calibration         -> mmm-testen-en-kalibreren
8.  Fit
9.  Diagnostics, baseline first   -> mmm-modelcontrole
10. Validation and sensitivity    -> mmm-validatie
```

(Rollen per kolom → DAG en controls → opzet van de baseline → adstock, saturation en `l_max` → priors
in begrijpelijke eenheden → prior predictive check als poort → kalibreren met lift tests → fit →
diagnose, eerst de baseline → validatie en gevoeligheid.)

Stap 1–3 bepalen of het antwoord klopt. Stap 4–8 bepalen hoe precies het wordt geschat. Tijd in het
afstellen van de sampler in plaats van de opzet is bijna altijd verkeerd besteed.

---

## Bibliotheek

```python
from mmm_ai.spec import load_spec
from mmm_ai.prior_engine import recommend_priors
from mmm_ai.model_factory import compile_spec
from mmm_ai.fit_runner import run_fit

spec = load_spec("mmm-workspace/spec.yaml")
priors = recommend_priors(spec)
result = compile_spec(spec, priors=priors)   # .model, .code, .unsupported, .warnings
metrics = run_fit(spec, priors=priors)
```

Slash-commando's: `/mmm-priors-voorstellen`, `/mmm-model-bouwen`, `/mmm-model-doorrekenen`.
