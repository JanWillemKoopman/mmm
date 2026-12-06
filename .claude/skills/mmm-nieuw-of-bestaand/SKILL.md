---
name: mmm-nieuw-of-bestaand
description: |
  Keuzehulp voor een nieuw MMM (greenfield) of een bestaand MMM (brownfield). Gebruik bij de vraag of je een nieuw MMM vanaf nul begint of een bestaand model verbetert, of bij het ontwerpen van de aanpak voor een bedrijf dat al ervaring met MMM heeft.
---

# Nieuw (greenfield) of bestaand (brownfield) MMM

## Begrippen

**Greenfield**: een MMM vanaf nul bouwen, zonder eerder gefit model. Alle priors zijn schattingen
uit de catalogus met kanaalsoorten. Bredere priors, zodat de data kan spreken.

**Brownfield**: een bestaand MMM verbeteren of doorlichten. Er is een eerder gefit model (een
InferenceData-bestand `.nc`). De posteriors uit de vorige run kunnen de priors voor de volgende run
aanscherpen.

## Keuzehulp

| Signaal | Waarschijnlijk antwoord |
|--------|--------------|
| Voor het eerst een MMM | Greenfield |
| Er is een bestaand idata-bestand `.nc` | Brownfield |
| Het vorige model had problemen met convergence | Brownfield (opnieuw fitten met betere priors) |
| Andere kanalen of een andere target | Greenfield (andere opbouw van het model) |
| Hetzelfde model, een andere periode | Brownfield |
| Ander bureau, zelfde bedrijf | Mogelijk brownfield, als de spec van het vorige model beschikbaar is |

## Aanpak bij greenfield

1. Brede priors uit de standaardwaarden per kanaalsoort in `prior_catalog.yaml`
2. Nog breder als de data dun is (`data_quality_tier = WARN`)
3. Prior predictive check: het 90%-interval moet de waargenomen reeks van de target bevatten
4. Toernooi over `l_max`, soort saturation en Fourier-modes
5. Eindfit met de instelling `SAMPLER_FINAL` (draws=2000, tune=3000, chains=4, target_accept=0.99)

## Aanpak bij brownfield

1. Laad de bestaande `model.nc` (een `xarray.DataTree` in pymc-marketing 1.x) en haal de
   samenvattende posterior-statistieken eruit
2. Gebruik het posterior-gemiddelde als nieuwe prior-mu en `posterior_std * 0.7` als nieuwe sigma
   (aanscherpfactor)
3. Zet (mu, sigma) met moment-matching terug naar de parameters van de verdeling
4. Dit doet `/mmm-model-verbeteren` ook in de verfijningsstap met de posterior
5. Belangrijke controle: zijn de aangescherpte priors nog wetenschappelijk aannemelijk? Scherp niet
   te ver aan.

## Code om priors aan te scherpen (brownfield)

```python
from mmm_ai.iter_loop import tighten_priors_from_posterior
import arviz as az

idata = az.from_netcdf("mmm-workspace/runs/best-run/model.nc")
posterior_stats = {
    var: {"mean": float(idata.posterior[var].mean()), "std": float(idata.posterior[var].std())}
    for var in ["adstock_alpha", "saturation_lam"]
    if var in idata.posterior
}
tight_config = tighten_priors_from_posterior(existing_model_config, posterior_stats, tighten_factor=0.7)
```

## Opzet met reeks A/B/C langs de funnel

Voor een volledige marketinganalyse draai je losse modellen per stap in de funnel. Elk heeft een
eigen `spec.yaml`:

| Reeks | Target | Kanalen | Opmerking |
|--------|--------|---------|-------|
| A (Verkoop) | Omzet of conversies | Alle mediaspend | De belangrijkste bedrijfsuitkomst |
| B (Bekendheid) | Zoekvolume (GQV) | Alleen kanalen zonder SEM | SEM uitgesloten: dat is een cirkelredenering |
| C (SEM-funnel) | SEM-clicks | Kanalen zonder SEM | Zoekvolume als control opnemen |

Het echte rendement van een kanaal kan in reeks A te laag uitvallen als het via bekendheid werkt
(Meta → zoekinteresse → SEM-clicks → verkoop). De modellen van reeks B en C laten dat indirecte
effect zien.
