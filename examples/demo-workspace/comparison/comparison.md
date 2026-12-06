# Framework comparison

Training 2022-01-03 → 2023-09-25 (91 periods); holdout 2023-10-02 → 2023-12-25 (13 periods).

**Recommendation:** no single model — Converged models tie on holdout error. Report both; use channels where they agree for decisions.

## Findings

- **forecast** — Holdout error is a tie (best 1.0%, next 1.3%). *Forecast accuracy does not separate the models; decide on agreement and plausibility instead.*
- **identification** — The models disagree on ['social']. *The data cannot pin these channels down. Do not move large budgets on them; test them first (/mmm-experiment-plan).*
- **robust** — The models agree, with reasonably tight intervals, on ['paid_search', 'email']. *These are the most decision-ready numbers.*
- **baseline** — At least one model attributes more than 80% of the outcome to media. *That is rarely plausible; review priors and missing controls.*

## Fit and trust

| Model | Holdout MAPE | Holdout wMAPE | Train MAPE | Max R-hat | Min ESS | Divergences | Baseline share |
|---|---|---|---|---|---|---|---|
| meridian (2026-12-06_meridian_holdout) | 1.3% | 1.2% | 1.5% | 1.007 | 1175 | 0 | 13% [-1%, 23%] |
| pymc-marketing (2026-12-06_pymc_holdout) | 1.0% | 1.0% | 1.3% | 1.001 | 3157 | 0 | 26% [17%, 34%] |

## ROAS by channel (mean [90% interval])

| Channel | meridian (2026-12-06_meridian_holdout) | pymc-marketing (2026-12-06_pymc_holdout) | Agreement |
|---|---|---|---|
| paid_search | 2.64 [2.13, 3.42] | 2.02 [1.7, 2.45] | agree-precise |
| social | 3.91 [3.74, 4.1] | 3.47 [3.34, 3.6] | disagree |
| email | 7.69 [5.32, 11.2] | 7.63 [5.24, 10.9] | agree-precise |

## Contribution share by channel

| Channel | meridian (2026-12-06_meridian_holdout) | pymc-marketing (2026-12-06_pymc_holdout) |
|---|---|---|
| paid_search | 41% [33%, 53%] | 31% [26%, 38%] |
| social | 29% [28%, 31%] | 26% [25%, 27%] |
| email | 16% [11%, 24%] | 16% [11%, 23%] |

## Notes

- Meridian uses its default ROI priors here; pymc-marketing uses the plugin's prior engine. Part of any difference between them comes from the priors.
- Yearly seasonality passed to Meridian as 4 Fourier controls (2 modes), matching the pymc-marketing model.
