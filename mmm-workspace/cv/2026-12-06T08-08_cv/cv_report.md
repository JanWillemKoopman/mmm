# Time-slice cross-validation `2026-12-06T08-08_cv`

3 folds · eerste trainingsperiode 65 · horizon 13 · stap 13 · sampler {'draws': 1000, 'tune': 1500, 'chains': 4, 'target_accept': 0.95}

| Fold | Training t/m | Test | R² train | R² test | MAPE test |
|---|---|---|---|---|---|
| 1 | 2023-03-27 | 2023-04-03 – 2023-06-26 | 0.963 | 0.968 | 1.5% |
| 2 | 2023-06-26 | 2023-07-03 – 2023-09-25 | 0.963 | 0.986 | 1.7% |
| 3 | 2023-09-25 | 2023-10-02 – 2023-12-25 | 0.966 | 0.978 | 1.0% |

**Gemiddeld:** R² test 0.977, MAPE test 1.4%, verschil train−test -0.013

## ROAS per fold (gemiddelde [5% – 95%])

| Kanaal | Fold 1 | Fold 2 | Fold 3 |
|---|---|---|---|
| paid_search | 2.27 [1.79 – 2.88] | 2.10 [1.72 – 2.58] | 2.01 [1.70 – 2.42] |
| social | 3.47 [3.31 – 3.64] | 3.47 [3.32 – 3.62] | 3.47 [3.34 – 3.61] |
| email | 7.48 [4.81 – 11.17] | 6.54 [4.39 – 9.70] | 7.53 [5.12 – 10.79] |
