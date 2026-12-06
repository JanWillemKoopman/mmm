# MMM results summary

Target **EUR** · training 2022-01-03 → 2023-12-25

## pymc-marketing · 2026-12-06_final_alldata

- Holdout MAPE — · train MAPE 1.2%
- Baseline share 26.9% [18.5%, 33.8%]
- Max R-hat 1 · min ESS 2,793 · divergences 0

| Channel | Spend | Share | ROAS | Marginal |
|---|---|---|---|---|
| paid_search | 1,585,060 | 30.8% [26.7%, 35.8%] | 2 [1.74, 2.33] | 1.52 [1.38, 1.64] |
| social | 781,788 | 26.2% [25.3%, 27.2%] | 3.46 [3.34, 3.59] | 3.24 [3.14, 3.33] |
| email | 219,675 | 16.1% [11.1%, 22.6%] | 7.54 [5.23, 10.6] | 4.01 [3.25, 4.79] |

![fit_holdout](figures/2026-12-06_final_alldata/fit_holdout.png)
![decomposition](figures/2026-12-06_final_alldata/decomposition.png)
![contribution_share](figures/2026-12-06_final_alldata/contribution_share.png)
![roas](figures/2026-12-06_final_alldata/roas.png)
![response_curves](figures/2026-12-06_final_alldata/response_curves.png)

Intervals are 90% posterior intervals; contribution and ROAS cover the training window.
