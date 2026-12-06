---
name: mmm-stapsgewijs-verbeteren
description: |
  Hoe het stapsgewijs verbeteren van een MMM werkt: modelkeuze via een toernooi en priors aanscherpen met de posterior. Gebruik bij het ontwerpen of draaien van de verbeterlus, het begrijpen van de toernooiscore, uitzoeken waarom het verbeteren vastliep, of het uitleggen van de verfijningsaanpak aan stakeholders.
---

# Een MMM stap voor stap verbeteren

## Opbouw

De verbeterlus heeft twee fases:

### Fase 1: Toernooi
Draai N varianten van het model tegelijk (verschillende instellingen van de hyperparameters), geef
elk een score en kies de winnaar.

### Fase 2: Verfijnen met de posterior
Gebruik de posterior van de winnaar om de priors aan te scherpen, en draai het toernooi opnieuw
vanaf dat betere startpunt. Herhaal tot de score niet meer stijgt.

## Varianten maken

Elke toernooironde maakt varianten door een rooster af te zoeken:

| As | Geprobeerde waarden |
|------|-------------|
| `l_max` (adstock-venster) | bijvoorbeeld 4, 8, 12 |
| Fourier-modes | bijvoorbeeld 6, 8, 12 |
| Vermenigvuldiger voor de breedte van de priors | bijvoorbeeld 0.7, 1.0, 1.5 (schaalt sigma) |

6 varianten per ronde is een goede standaard voor weekdata met gemiddelde rekenkracht.

## Samengestelde scorefunctie

```python
score = cv_r2 * overfit_penalty * convergence_factor * plausibility_factor

# Components:
cv_r2 = cross_validation_r_squared  # from TimeSliceCrossValidator
overfit_penalty = max(0, 1 - overfit_gap * 2)  # 0 if gap >= 0.5
convergence_factor = 1.0 if converged else 0.5  # binary penalty for non-convergence
plausibility_factor = 1.0 if plausible else 0.8  # soft penalty for implausible attribution
```

Hogere score = beter. Een score van 1.0 is perfect (CV R²=1, geen overfit, geconvergeerd,
aannemelijk).

## Herkennen dat de score niet meer stijgt

De lus stopt eerder als:
- De score `patience` rondes achter elkaar minder dan 0.01 stijgt (standaard patience=2)
- `max_rounds` is bereikt (standaard 3)

## Priors aanscherpen met de posterior

Haal na het kiezen van de winnaar van de ronde de posterior-statistieken op en scherp de priors aan:

```python
# For each channel parameter (adstock_alpha, saturation_lam):
new_mu = posterior_mean
new_sigma = posterior_std * tighten_factor  # default 0.7

# Then moment-match back to distribution parameters:
# adstock_alpha: Beta(alpha, beta) via beta_moment_match(new_mu, new_sigma)
# saturation_lam: Gamma(alpha, beta) via gamma_moment_match(new_mu, new_sigma)
```

**Veiligheidscontrole**: zou de aangescherpte sigma kleiner worden dan 0.01, zet hem dan op 0.01,
om ontaarde verdelingen te voorkomen.

## Leaderboard

Alle runs worden bijgehouden in `mmm-workspace/leaderboard.json`:
```json
{
  "runs": [
    {
      "run_id": "2026-05-10T14-22_v01",
      "round": 1,
      "variant": "l_max=8_fourier=8_width=1.0",
      "score": 0.74,
      "cv_r2": 0.82,
      "overfit_gap": 0.04,
      "converged": true,
      "n_divergences": 0
    }
  ],
  "best_run_id": "2026-05-10T14-22_v01",
  "best_score": 0.74
}
```

## Een bestaand model verbeteren (brownfield)

Bij brownfield-projecten begint de eerste toernooironde met priors die zijn aangescherpt uit de
bestaande `model.nc`. Dat komt neer op een verfijningsstap met de posterior van het bestaande model.
De rondes daarna volgen de gewone toernooiaanpak.

## De lus draaien

```python
from mmm_ai.iter_loop import run_tournament

run_tournament(
    spec_path="mmm-workspace/spec.yaml",
    model_config_path="mmm-workspace/priors/model_config.json",
    max_rounds=3,
    n_variants_per_round=6,
    patience=2,
    base=".",
)
```

Draai het met het slash-commando: `/mmm-model-verbeteren`
