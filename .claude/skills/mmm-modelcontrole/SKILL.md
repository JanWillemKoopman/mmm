---
name: mmm-modelcontrole
description: |
  De diagnose van een gefit MMM: convergence (r-hat, ESS, divergences, BFMI), kwaliteit van de fit, overfitting, gezondheid van de baseline, wat de data aan de priors veranderde, en of de toewijzing aan kanalen aannemelijk is. Gebruik bij de vraag of een model te vertrouwen is, bij het debuggen van mislukte sampling, bij het lezen van uitvoer van ArviZ 1.x, bij de keuze of uitkomsten veilig te melden zijn, of bij het uitzoeken waarom een model niet convergeert of slecht fit.
---

# De diagnose van een MMM

Lees de controles in deze volgorde. Een antwoord in een latere stap betekent niets als een eerdere
stap mislukte: ROAS lezen uit een model met r-hat 1,3 is koffiedik kijken, hoe mooi de R² ook is.

```
1. Convergence   — did the sampler explore the posterior at all?
2. Fit           — does it reproduce its training data?
3. Generalisation— does it reproduce data it has not seen?
4. Baseline      — is the decomposition structurally sane?
5. Learning      — did the data move the priors?
6. Plausibility  — do the channel effects survive contact with what we know?
```

In gewone woorden: 1. is het rekenwerk goed gegaan; 2. past het model op de trainingsdata; 3.
voorspelt het data die het niet kende; 4. klopt de opdeling in grote lijnen; 5. heeft de data iets
aan de priors veranderd; 6. kloppen de kanaaleffecten met wat we weten.

```python
from mmm_ai.diagnostics import run_diagnostics
findings = run_diagnostics("run-id", idata=mmm.idata, spend_totals=totals)
```

Geschreven voor ArviZ >= 1.2, waarin inference data een `xarray.DataTree` is en `az.waic` niet meer
bestaat.

---

## 1. Convergence

| Controle | Doel | Fout | Lees als |
|---|---|---|---|
| r-hat | ≤ 1,01 | > 1,05 | De chains zijn het eens over waar de posterior ligt |
| ESS bulk | ≥ 400 (≥100 per chain) | < 200 | Genoeg onafhankelijke samples voor het gemiddelde |
| ESS tail | ≥ 400 | < 200 | Genoeg voor de randen van het interval |
| Divergences | 0 | > 0 | De sampler kon elk gebied bereiken |
| BFMI | ≥ 0,2 | < 0,2 | De energieverdeling is goed verkend |

```python
import arviz as az
s = az.summary(mmm.idata)   # columns: mean, sd, eti89_lb, eti89_ub, ess_bulk, ess_tail, r_hat, mcse_*
print(s["r_hat"].max(), s["ess_bulk"].min())
print(int(mmm.idata["sample_stats"]["diverging"].sum()))
```

**r-hat 1,01, niet 1,05.** De rank-normalised drempel (Vehtari e.a. 2021) is 1,01, en daar
waarschuwt PyMC bij. De oudere afspraak van 1,05 is te ruim voor een model waarvan de uitvoer budget
verschuift.

**Divergences zijn vertekening, geen ruis.** Ze betekenen dat de sampler een deel van de posterior
niet kon doorlopen, dus de samples missen stelselmatig een gebied. Nul is het enige aanvaardbare
aantal.

**Kijk *welke* parameter faalt.** Faalt de `saturation_beta` van één kanaal, dan is dat een ander
probleem dan als alles faalt: meestal is dat kanaal niet te onderscheiden, en de oplossing zit in de
opzet, niet in de sampler.

### Debuggen

```
Divergences
  1. target_accept 0.9 -> 0.95 -> 0.99
  2. Still diverging? The geometry is the problem, not the step size:
     - a channel with almost no spend variation creates a funnel
       (beta and lam trade off with nothing to pin them)
     - a prior in conflict with the data
     - a lift-test constraint the model cannot satisfy
  3. Fix the specification: group collinear channels, drop unidentified ones,
     widen or re-centre the offending prior.

High r-hat
  1. More tune (3000+). Adaptation, not sampling, is usually the shortfall.
  2. az.plot_trace on the worst parameter: multimodal? chains in different places?
  3. Multimodality in MMM usually means two channels can swap roles — a
     collinearity problem with a sampling symptom.

Low ESS
  1. More draws.
  2. If ESS is low only for one parameter, check its autocorrelation:
     high autocorrelation with good r-hat means a badly scaled prior.

Sampling is glacial
  - l_max is large (convolution cost scales with it) — but do not truncate a real tail
  - too many channels for the data
  - target_accept at 0.99 by default: raise it in response to divergences, not as a habit
```

Kort: bij divergences eerst `target_accept` omhoog, en blijven ze, dan zit het probleem in de opzet
(een kanaal zonder variatie, een prior die botst met de data, een lift test die niet te halen is).
Bij een hoge r-hat meer tune, en kijk of twee kanalen van rol kunnen wisselen. Bij lage ESS meer
draws. Traag samplen komt door een grote `l_max`, te veel kanalen, of een onnodig hoge
`target_accept`.

De algemene regel: **de meeste problemen met convergence zijn problemen met onderscheidbaarheid
(identifiability).** Kan de data twee kanalen niet uit elkaar houden, dan helpt geen enkele
instelling van de sampler.

---

## 2. Fit

```python
from mmm_ai.fit_runner import compute_insample_metrics
compute_insample_metrics(mmm, y, spec)   # R², MAPE, wMAPE — per draw, with intervals
```

**Bereken maten per posterior-draw en vat ze daarna samen.** `E[f(x)] ≠ f(E[x])`: de R² van het
posterior-gemiddelde strijkt ruis weg die het model nooit echt heeft verklaard, en is te optimistisch.
Maten per draw op de posterior *predictive* tellen de waarnemingsruis mee, dus ze zijn lager, en ze
zijn het eerlijke getal. Vergelijk tussen runs alleen gelijke maten.

| Maat | Redelijk | Lees als |
|---|---|---|
| R² op de trainingsdata | 0,75–0,95 | Onder 0,5: er ontbreekt iets wezenlijks. Boven 0,98: vermoed lekkage |
| MAPE | < 15% | Gevoelig voor kleine waarden van de target |
| wMAPE | < 15% | Robuuster; heeft de voorkeur |

**Een R² boven 0,98 is een waarschuwing, geen triomf.** Zoek een control die eigenlijk de target
benadert: verkoop van vorige week, verkoop van vorig jaar, een "baselineprognose" die uit de target is
afgeleid. Een bijna perfect MMM lekt bijna altijd.

---

## 3. Voorspellen op nieuwe data

```python
overfit_gap = in_sample_r2 - cv_r2
```

| Gat | Lees als |
|---|---|
| < 0,05 | Voorspelt goed op nieuwe data |
| 0,05–0,20 | Aanvaardbaar |
| > 0,20 | Uit het hoofd geleerd. Scherp priors aan, verlaag de Fourier-orde, voeg samenhangende kanalen samen |

**Zonder CV is onbekend hoe het op nieuwe data voorspelt.** Een model dat nooit een onbekende week
heeft moeten voorspellen, is niet gevalideerd. Stabiliteit van de parameters over de folds
(`mmm.plot.param_stability()`) telt even zwaar als de hoogte van de R²: een model kan goed voorspellen
terwijl de toewijzing tussen folds heen en weer slingert, en de toewijzing is wat je verkoopt. Zie
`mmm-validatie`.

---

## 4. Gezondheid van de baseline

```python
from mmm_ai.diagnostics import decompose, check_baseline
dec = decompose(mmm.idata)
print(dec["shares"])                       # intercept / trend / seasonality / controls / media
print(check_baseline(mmm.idata, decomposition=dec))
```

| Controle | Gezond | Een fout betekent |
|---|---|---|
| Negatieve periodes | 0 | Het model beweert dat het bedrijf zonder marketing minder dan niets zou verkopen. Elk kanaalgetal is opgeblazen |
| Aandeel baseline | 50–90% | Onder 30%: een ontbrekende verklarende factor wordt aan media toegeschreven. Boven 95%: de baseline eet de media op |
| Verloop begin→eind | binnen ±50% | Een ontbrekende structurele variabele |

**Controleer dit vóór welke ROAS dan ook.** Het is de snelste manier om een kapot model te vinden, en
de controle die het vaakst wordt overgeslagen. Zie `mmm-basislijn-en-trend` voor wat je bij elke fout
doet.

---

## 5. Heeft de data ons iets geleerd?

```python
from mmm_ai.diagnostics import check_prior_contraction
check_prior_contraction(mmm.idata)     # needs the prior group
```

Contraction = `1 - sd(posterior)/sd(prior)`.

| Contraction | Lees als |
|---|---|
| > 0,5 | De data heeft deze parameter bepaald |
| 0,2–0,5 | Deels door de data bepaald |
| < 0,2 | **Door de prior bepaald**: de posterior herhaalt je aanname |

Draai `sample_prior_predictive` vóór het fitten, anders kan deze controle niet. Het is de eerlijke
versie van "prior pull": een vuistregel bij de grenzen gokt, contraction meet.

Een parameter die door de prior wordt bepaald, is geen fout: sommige kanalen zijn echt niet te
onderscheiden uit vlakke spend die altijd aan staat. Het is wel een plicht bij het rapporteren. Een
ROAS die door de prior wordt bepaald presenteren als bevinding, is hoe een aanname een
budgetbeslissing wordt.

---

## 6. Aannemelijkheid

| Controle | Drempel | Een fout betekent meestal |
|---|---|---|
| Aandeel media in de target | < 60% | Uitgehongerde baseline; ontbrekende prijs of distributie |
| Aandeel van één kanaal | < 70% (≥3 kanalen) | Collineariteit: controleer VIF en de correlatiematrix van de spend |
| Negatieve bijdragen | geen | Spend gedateerd op factuur in plaats van levering, of collineariteit met een variabele met tegengesteld teken |
| Afgeleide ROAS/CPA | klopt in orde van grootte met kennis van het bedrijf | Een schaalfout, meestal niet teruggeschaalde bijdragen |
| Bijdragen tellen op tot de target | precies (identity-link) | Normalisatie, niet uitgespreide intercept, of een log-link |

```python
from mmm_ai.diagnostics import check_attribution_plausibility
check_attribution_plausibility(mmm.idata, spend_totals={"tv": 1_200_000, "sem": 800_000})
```

`spend_totals` moet in de eigen eenheden van de target zijn: bijdragen worden eerst teruggeschaald
met `target_scale`, zodat beide kanten van de verhouding kloppen.

---

## 7. Modellen vergelijken

```python
import arviz as az
az.compare({"baseline": idata_a, "with_trend": idata_b})
```

`az.waic` is verdwenen in ArviZ 1.x. LOO-PSIS is sowieso beter, omdat Pareto-k je vertelt wanneer de
benadering zelf onbetrouwbaar is.

Twee waarschuwingen. LOO op een tijdreeks is te optimistisch: het laat losse punten weg uit een reeks
die in de tijd samenhangt, dus een model dat lokale structuur uit het hoofd leert, scoort goed. En een
betere voorspelscore betekent geen betere toewijzing: een flexibele baseline wint meestal op LOO en
wijst minder aan media toe, dus alleen op LOO kiezen duwt je stelselmatig naar modellen die zeggen dat
marketing niets doet. Gebruik het als beslisser tussen vergelijkbare modellen, nooit als vervanging
van time-slice CV.

---

## 8. Grafieken die echt het bekijken waard zijn

```python
mmm.plot.posterior_predictive()             # does it track the series, and where does it miss?
mmm.plot.residuals_over_time()              # structure in residuals = a missing variable
mmm.plot.prior_vs_posterior(var="adstock_alpha")
mmm.plot.saturation_curves_scatter()        # where does the observed data stop?
mmm.plot.waterfall_components_decomposition()
mmm.plot.param_stability()                  # across CV folds
az.plot_trace(mmm.idata, var_names=["saturation_beta"])
az.plot_energy(mmm.idata)
```

`residuals_over_time` levert het meest op. Structuur in de residuen (een reeks positieve fouten, een
seizoensgolf, een sprong) is een variabele die je niet hebt opgenomen, en de grafiek vertelt je
*wanneer* je ernaar moet zoeken.

`saturation_curves_scatter` is de tweede: die laat zien waar de waargenomen spend ophoudt, en dus waar
de curve extrapolatie wordt.

---

## 9. Snelle triage

```
Won't converge
  divergences -> target_accept, then the specification (identifiability)
  r-hat high  -> more tune, then check for multimodality
  low ESS     -> more draws, then check prior scaling

Converges but fits badly
  R² < 0.5    -> missing control, structural break, wrong target
  residuals show structure -> the plot tells you when; go find what happened
  CV gap > 0.2 -> too many parameters for the data

Fits but the answer is wrong
  baseline negative or tiny -> missing driver (price, distribution, trend)
  one channel dominates     -> collinearity
  channel negative          -> date alignment, then collinearity
  prior-dominated           -> not identified; report as an assumption, and test it
  media share > 60%         -> baseline starved
```

Kort: convergeert niet → eerst de sampler, dan de opzet. Convergeert maar fit slecht → zoek de
ontbrekende control of breuk. Fit maar het antwoord klopt niet → baseline, collineariteit, datums, of
een parameter die door de prior wordt bepaald.

---

## 10. Wat je meldt

Het DS-rapport moet in gewone woorden zeggen:

* De status van de convergence en elke parameter die faalde.
* De fit op de trainingsdata en op nieuwe data, en het gat ertussen.
* Het aandeel van de baseline, en of die ooit negatief werd.
* Welke parameters door de prior werden bepaald.
* Welke kanalen met een experiment zijn gekalibreerd en welke zijn afgeleid.
* Wat het antwoord zou veranderen.

Die lijst vertelt een lezer hoeveel hij elk getal kan vertrouwen, en daar is een diagnosehoofdstuk
voor.

---

## Bibliotheek

```python
from mmm_ai.diagnostics import (
    run_diagnostics, decompose, check_convergence, check_baseline,
    check_prior_contraction, check_attribution_plausibility, compare_models,
)
```

Drempels: `RHAT_TARGET=1.01`, `RHAT_FAIL=1.05`, `ESS_THRESHOLD=400`,
`OVERFIT_GAP_THRESHOLD=0.20`, `CONTRACTION_MIN=0.20`, `BFMI_THRESHOLD=0.2`.

Slash-commando: `/mmm-model-controleren`.
