---
name: mmm-robyn
description: |
  Naslag en praktijkgids voor Meta Robyn, gecontroleerd tegen Robyn 3.12.1 (R). Gebruik bij het bouwen, beoordelen of debuggen van een Robyn-model, het zetten van grenzen voor hyperparameters, het lezen van het Pareto-front en DECOMP.RSSD, het gebruik van calibration_input, het draaien van robyn_allocator of robyn_refresh, of het omzetten van een model tussen Robyn en een Bayesiaans framework.
---

# Meta Robyn (gecontroleerd tegen v3.12.1, CRAN, mei 2026)

Robyn is het open-source MMM van Meta: R, ridge regression, en hyperparameters die worden gezocht met
een evolutionair algoritme (Nevergrad, via reticulate). Het is **frequentistisch**, en dat ene
verschil werkt door in alles hieronder.

Installeren: `install.packages("Robyn")` plus Pythons `nevergrad` via reticulate.
Vereist R ≥ 4.0.

---

## 1. Wat "frequentistisch" verandert

| | Bayesiaans (pymc-marketing, Meridian) | Robyn |
|---|---|---|
| Voorkennis | verdelingen | **grenzen** voor hyperparameters + tekenvoorwaarden |
| Uitvoer | een posterior | een **Pareto-front van veel modellen** |
| Onzekerheid | credible intervals | spreiding over de Pareto-set + bootstrap-intervallen voor de decompositie |
| Regularisatie | priors | ridge-straf, lambda gekozen via CV |
| Kalibratie met experimenten | term in de likelihood / prior | een derde **doelfunctie** |
| Modelkeuze | modelvergelijking | kies één oplossing van het front |

Twee praktische gevolgen:

* **Grenzen verliezen informatie.** Een stellige en een vage overtuiging met hetzelfde bereik worden
  hetzelfde. Er is geen manier om te zeggen "waarschijnlijk 0,6, maar ik weet het niet zeker".
* **Het Pareto-front is geen posterior.** De spreiding laat zien welke hyperparameters de zoektocht
  toevallig vond die de doelen tegen elkaar afwegen, geen kansverdeling over de waarden van de
  parameters. Het melden alsof het een credible interval is, is een categoriefout, en een veel
  gemaakte.

De echte kracht van Robyn is snel verkennen en zijn allocator; het is een sterke keuze als je snel
veel landelijke modellen nodig hebt en lift tests hebt om ze te verankeren.

---

## 2. De drie doelen

Robyn optimaliseert tegelijk:

* **NRMSE**: de fit.
* **DECOMP.RSSD**: de afstand tussen het *effectaandeel* van elk kanaal en zijn *spendaandeel*.
* **MAPE (lift)**: alleen als `calibration_input` is meegegeven; de afstand tot je gemeten lifts.

**DECOMP.RSSD verdient een kritische blik.** Het bestraft oplossingen waarin het aandeel in de
bijdrage van een kanaal afwijkt van zijn aandeel in de spend, met als redenering dat een sterk
afwijkende verdeling meestal een bijeffect van het modelleren is. Dat is een *prior*, een sterke,
uitgedrukt als straf, en het trekt de uitkomsten naar "alles presteert ongeveer zoals zijn budget
doet vermoeden". Is je hypothese dat één kanaal flink verkeerd wordt geïnvesteerd, dan werkt dit doel
tegen het vinden daarvan. `rssd_zero_penalty = TRUE` bestraft daarnaast kanalen met een coëfficiënt
van nul.

---

## 3. Invoer

```r
InputCollect <- robyn_inputs(
  dt_input = dt_input,
  dep_var = "revenue",
  dep_var_type = "revenue",          # or "conversion"
  date_var = "date",
  paid_media_spends = c("tv_spend", "sem_spend", "social_spend"),
  paid_media_vars   = c("tv_grps",  "sem_clicks", "social_impressions"),
  paid_media_signs  = c("positive", "positive", "positive"),
  organic_vars  = c("email_sends", "organic_social"),
  organic_signs = c("positive", "positive"),
  context_vars  = c("price_index", "competitor_spend", "acv"),
  context_signs = c("negative", "negative", "positive"),
  factor_vars   = c("promo_flag"),
  prophet_country = "GB",
  prophet_vars  = c("trend", "season", "holiday"),
  prophet_signs = c("default", "default", "default"),
  adstock = "geometric",             # geometric | weibull_cdf | weibull_pdf
  window_start = "2023-01-02",
  window_end   = "2025-12-29"
)
```

* `paid_media_spends` en `paid_media_vars` lopen **parallel en op dezelfde volgorde**. Vars mogen
  blootstelling (exposure) zijn; spends zijn altijd kosten.
* **Organische variabelen hebben geen spend en dus geen ROAS.** Robyn dwingt dat af in de opbouw,
  meer dan de meeste werkwijzen voor elkaar krijgen.
* `context_vars` bevat confounders *en* zakelijke knoppen. Gebruik `context_signs`: een
  prijsvariabele zonder tekenvoorwaarde is een gemiste voorwaarde.
* **Prophet** levert trend, seizoen en feestdagen. Bouw niet ook nog zelf kalenderdummies; dan tel je
  dubbel en krijgen media te weinig.
* `window_start` / `window_end` zetten het modelvenster en houden eerdere rijen beschikbaar om de
  adstock op te warmen: hetzelfde idee als de langere media-as van Meridian.

---

## 4. Hyperparameters

Grenzen, geen priors. `hyper_names(adstock, all_media)` maakt de vereiste namen aan.

| Adstock | Parameters |
|---|---|
| `geometric` | `<channel>_thetas`: verval per periode, [0, 1) |
| `weibull_cdf` / `weibull_pdf` | `<channel>_shapes`, `<channel>_scales` |

Saturation is altijd Hill: `<channel>_alphas` (exponent; > 1 geeft een S-curve) en
`<channel>_gammas` (buigpunt als fractie van het bereik van het kanaal).

```r
hyperparameters <- list(
  tv_spend_thetas = c(0.6, 0.9),      # long carryover
  tv_spend_alphas = c(0.5, 3),
  tv_spend_gammas = c(0.3, 1),
  sem_spend_thetas = c(0.0, 0.3),     # short carryover
  sem_spend_alphas = c(0.5, 3),
  sem_spend_gammas = c(0.3, 1),
  train_size = c(0.5, 0.8)            # time-series validation split, searched
)
```

Via de theta-grenzen komt kennis van het kanaal binnen. `theta` is het geometrische verval per
periode, dus een halfwaardetijd van h periodes betekent `theta = 0.5^(1/h)`: 3,5 week → ≈ 0,82,
0,5 week → ≈ 0,25. Zet de grenzen daaromheen, ruim genoeg om de data te laten spreken.

Een hyperparameter vastzetten op één waarde (`c(0.8, 0.8)`) is hoe je een harde overtuiging oplegt:
het enige middel dat er is.

---

## 5. Kalibratie

```r
calibration_input <- data.frame(
  channel = c("tv_spend", "social_spend"),
  liftStartDate = as.Date(c("2025-03-03", "2025-06-02")),
  liftEndDate   = as.Date(c("2025-04-14", "2025-06-30")),
  liftAbs = c(1500, 380),
  spend   = c(60000, 20000),
  confidence = c(0.9, 0.85),
  metric = c("revenue", "revenue"),
  calibration_scope = c("immediate", "immediate")
)
InputCollect <- robyn_inputs(InputCollect = InputCollect,
                             calibration_input = calibration_input)
```

`confidence < 0.8` geeft een waarschuwing over lage zekerheid. `calibration_scope` is `"immediate"`
(alleen het kanaal) of `"total"` (een test over meerdere kanalen).

Dit voegt MAPE tot de lift toe als derde doel: Robyn **geeft de voorkeur aan** modellen die met je
tests kloppen, maar **eist** het niet. Zwakker dan een term in een Bayesiaanse likelihood, maar nog
steeds de waardevolste invoer die je het kunt geven.

`robyn_calibrate()` is een andere functie: die fit saturation-curves op externe data over spend en
respons, om grenzen voor hyperparameters te bepalen.

---

## 6. Draaien

```r
OutputModels <- robyn_run(
  InputCollect = InputCollect,
  iterations = 2000, trials = 5,
  ts_validation = TRUE,          # hold out a tail; leave TRUE
  add_penalty_factor = FALSE,
  rssd_zero_penalty = TRUE,
  nevergrad_algo = "TwoPointsDE",
  intercept = TRUE, intercept_sign = "non_negative",
  seed = 123
)

OutputCollect <- robyn_outputs(
  InputCollect, OutputModels,
  pareto_fronts = "auto",
  clusters = TRUE,               # groups similar solutions
  csv_out = "pareto", export = TRUE,
  plot_folder = "./robyn/"
)
```

`intercept_sign = "non_negative"` is de directe bescherming tegen een negatieve baseline: een betere
standaard dan achteraf het symptoom repareren.

**Convergence.** `robyn_converge()` controleert of de evolutionaire zoektocht is uitgevlakt. Komt
die niet tot rust, dan is het front willekeurig; verhoog `iterations` en `trials`.

**Een model kiezen.** `OutputCollect$allSolutions` geeft de Pareto-optimale oplossingen.
`clusters = TRUE` groepeert ze, zodat je *families* vergelijkt in plaats van ruis. Kies op: of de
one-pager aannemelijk is, of de decompositie klopt, de kalibratie-MAPE, en de stabiliteit binnen het
cluster; niet alleen op NRMSE. Leg daarna vast welk oplossings-ID je koos, want "het Robyn-model" is
zonder dat geen duidelijk ding.

---

## 7. Verdelen en verversen

```r
AllocatorCollect <- robyn_allocator(
  InputCollect = InputCollect, OutputCollect = OutputCollect,
  select_model = select_model,
  scenario = "max_response",          # or "target_efficiency"
  total_budget = 1000000,
  date_range = "last_12",
  channel_constr_low = 0.7, channel_constr_up = 1.5,
  channel_constr_multiplier = 3,
  constr_mode = "eq",                 # "eq" spends the budget, "ineq" may spend less
  optim_algo = "SLSQP_AUGLAG"
)
```

De allocator is een van de sterkste onderdelen van Robyn: snel, goed in beeld gebracht, en hij meldt
per kanaal waar het op de responscurve zit.

```r
RobynRefresh <- robyn_refresh(
  json_file = "RobynModel.json",
  dt_input = dt_input_new, dt_holidays = dt_prophet_holidays,
  refresh_steps = 13, refresh_iters = 1000, refresh_trials = 3
)
```

`robyn_refresh` fit opnieuw op nieuwe data, verankerd aan het vorige model, en houdt zo
kwartaalupdates stabiel. `robyn_write` / `robyn_read` / `robyn_recreate` bewaren een model als JSON:
zo maak je een uitkomst van Robyn herhaalbaar, en dat is elke keer de moeite waard.

---

## 8. Robyn tegenover de Bayesiaanse frameworks

| Punt | Robyn | Bayesiaans |
|---|---|---|
| Geo-panel | **niet ondersteund** (optellen, of één model per geo) | ingebouwd |
| Priors | grenzen + tekens | volledige verdelingen |
| Onzekerheid | spreiding op het Pareto-front + bootstrap-intervallen | posterior |
| Kalibratie | derde doel | term in de likelihood / prior |
| Seizoen | Prophet | Fourier / knots / HSGP |
| Adstock | één soort voor alle kanalen | per kanaal mogelijk |
| Saturation | alleen Hill | veel |
| Reach & frequency | nee | Meridian wel |
| Link | additief | identity of log (pymc-marketing) |
| Snelheid | snel, parallel | trager |
| Taal | R | Python |

**Wanneer Robyn het juiste gereedschap is:** landelijke modellen, teams die in R werken, snel veel
opzetten doorlopen, en situaties waarin de uitvoer van de allocator het eindproduct is.

**Wanneer niet:** geo-hiërarchieën; echte onzekerheid in getallen; vragen over reach & frequency;
mediatie of funnelstructuren; overal waar de DECOMP.RSSD-prior zou vechten tegen de hypothese die je
toetst.

`mmm_ai.backends.get_backend("robyn").translate(spec, priors=...)` maakt het R-script en geeft aan
wat de spec bij het omzetten verliest.

---

## 9. Wat er vaak misgaat

| Symptoom | Oorzaak |
|---|---|
| Heel verschillende modellen op het Pareto-front | Zoektocht niet tot rust gekomen, of data die het antwoord echt niet aanwijst. Controleer eerst `robyn_converge()` |
| Het effectaandeel van elk kanaal ≈ zijn spendaandeel | DECOMP.RSSD overheerst. Verlaag het gewicht via `objective_weights`, of aanvaard het als benoemde prior |
| Een kanaal krijgt coëfficiënt nul | Ridge heeft hem weggedrukt; controleer `rssd_zero_penalty` en de tekenvoorwaarde |
| Negatieve baseline | Zet `intercept_sign = "non_negative"`, en voeg de ontbrekende verklarende factor toe |
| Kalibratie genegeerd | `confidence` te laag, of datums buiten `window_start`/`window_end` |
| Uitkomsten niet herhaalbaar | Seed niet vastgezet, of de model-JSON nooit weggeschreven. Gebruik `robyn_write` |
| Namen van hyperparameters geweigerd | Maak ze aan met `hyper_names(adstock, all_media)` |
| Prophet en dummies allebei erin | Seizoen dubbel geteld; haal de zelfgebouwde dummies weg |
