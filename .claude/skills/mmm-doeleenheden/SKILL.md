---
name: mmm-doeleenheden
description: |
  Omgaan met de eenheid van de target in een MMM: targets in geld, aanwinsten of volume, CPA of ROAS als invalshoek, en omrekenen met een waarde per eenheid. Gebruik bij een target die geen geldbedrag is (bijvoorbeeld verkochte polissen, aanmeldingen, app-installaties), bij het ontwerpen van het veld target_unit in spec.yaml, of als een CFO-rapport zowel CPA als een ROAS in omzet moet laten zien.
---

# Eenheden van de target in een MMM

## Het kernprobleem

Een standaard-MMM gaat ervan uit dat de target omzet in een valuta is. Maar veel bedrijven:
- Modelleren verkochte polissen (1 polis ≠ €X: polissen verschillen in waarde)
- Modelleren app-installaties, aanmeldingen, leads, websitesessies
- Modelleren fysieke eenheden (verkochte auto's, ingediende claims)

Is de target geen geld, dan betekent "ROAS" niets zonder omrekening met een waarde per eenheid.
Gebruik dan **CPA (kosten per binnengehaalde eenheid)**.

## Indeling van de eenheid

```yaml
target_unit:
  kind: "monetary"    # ROAS framing: incremental_revenue / spend
  kind: "acquisition" # CPA framing: spend / incremental_units (policies, signups, etc.)
  kind: "volume"      # CPA framing: spend / incremental_units (installs, sessions, etc.)
```

## Brug met een waarde per eenheid

Voeg `value_per_unit` toe om in CFO-rapporten zowel CPA als een ROAS in omzet te laten zien:

```yaml
target_unit:
  kind: "acquisition"
  label: "policy"
  value_per_unit: 250.0  # average policy value in £
```

Met `value_per_unit` laat het CFO-rapport zien:
- CPA: €42 per polis (directe maat voor efficiëntie)
- ROAS in omzet: 5.9x (€250 × polissen / spend)

## Functies in de library

```python
from mmm_ai.target_units import is_monetary, spend_to_return_ratio, roas_label, cpa_label

# Check if monetary
if is_monetary(spec.target_unit):
    label = roas_label(spec.target_unit)  # e.g., "ROAS (£)"
else:
    label = cpa_label(spec.target_unit)   # e.g., "CPA (£/policy)"

# Compute CPA/ROAS for a channel
result = spend_to_return_ratio(spend=10000, incremental_units=238, unit=spec.target_unit)
# result: {"cpa": 42.0, "roas": 5.95, "unit_label": "policy"}
# roas is None if not monetary and no value_per_unit
```

## Voorbeelden per branche

| Branche | Targetkolom | kind | label | value_per_unit |
|----------|--------------|------|-------|---------------|
| Verzekeringen | `policies_sold` | acquisition | polis | 250.0 (optioneel) |
| SaaS | `trial_signups` | acquisition | aanmelding | 120.0 (optioneel, LTV) |
| Auto's | `test_drives` | acquisition | proefrit | null |
| E-commerce | `revenue` | monetary | € | null |
| App | `installs` | volume | installatie | 4.99 (optioneel) |
| Financieel | `mortgage_applications` | acquisition | aanvraag | null |

## Priors in de genormaliseerde ruimte

**Belangrijk**: alle MMM-priors werken op de genormaliseerde target (MaxAbsScaler). Die schaling
geldt hetzelfde, welke eenheid de target ook heeft. `sample_posterior_predictive()` geeft
genormaliseerde waarden tussen 0 en 1: vermenigvuldig met
`model.get_scales_as_xarray()["target_scale"]` om terug te gaan naar de oorspronkelijke schaal, in
de oorspronkelijke eenheid (polissen, aanmeldingen enzovoort).

ROAS en CPA moeten op de oorspronkelijke schaal worden berekend, niet op de genormaliseerde.
