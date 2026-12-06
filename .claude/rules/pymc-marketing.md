# PyMC-Marketing Plugin Guidelines

Route Bayesian marketing analytics tasks to the matching domain skill:

- Media Mix Modeling (standard & multidimensional MMM), adstock/saturation, lift tests, `BudgetOptimizer`: `pymc-marketing-mmm`
- Marketing causal DAGs, `TBFPC` causal discovery, confounders/mediators/colliders, endogeneity: `pymc-marketing-causal`

## Hard Invariants

1. **Check version pins first:** This repository pins pymc-marketing `1.5.0` with PyMC `6.4.0`, ArviZ `1.3.0`, pymc-extras `0.16.0` (see `requirements-lock.txt`); the lock file wins over any version stated in a skill. Inspect installed versions and signatures before generating code; never override environment pins without user confirmation.
2. **Validate domain assumptions:** Check prior predictive ROAS/saturation scales, convergence diagnostics, and business constraints before recommending budget shifts or CLV forecasts.
3. **Separate observational fit from causal claims:** State DAG assumptions explicitly and calibrate MMM attribution with lift tests/experiments whenever available.
