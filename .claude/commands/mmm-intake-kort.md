---
description: Korte intake voor een MMM-project in 5 vragen. Maakt ./mmm-workspace/spec.yaml met verstandige standaardwaarden. Draai /mmm-intakegesprek voor de volledige versie met 25 vragen.
---

# Korte MMM-intake

Je doet de korte intake voor een MMM-project. Die stelt 5 noodzakelijke vragen en maakt
`./mmm-workspace/spec.yaml` met verstandige standaardwaarden. Draai `/mmm-intakegesprek` voor de
volledige versie.

## Stap 1: Kijk of er al een spec is

Lees `./mmm-workspace/spec.yaml` als die bestaat. Bestaat hij, waarschuw de gebruiker dan:
> ⚠️ Er is al een spec.yaml. Als we doorgaan, wordt die overschreven. Hieronder staat de huidige spec.

Laat de eerste 30 regels van de bestaande spec zien. Ga daarna toch door (de gebruiker heeft het
commando zelf gestart).

## Stap 2: Maak de map voor de workspace

Draai: `mkdir -p ./mmm-workspace`

## Stap 3: Stel 5 vragen

Stel de gebruiker de volgende vragen **één voor één** (niet allemaal tegelijk):

**V1**: "Hoe heet het bedrijf?": leg vast als `company_name`

**V2**: "In welke branche zit het bedrijf? (bijvoorbeeld verzekeringen, retail, SaaS, auto's,
FMCG, telecom, financiële diensten, anders)": leg vast als `industry`

**V3**: "Wat is de belangrijkste markt of regio? (bijvoorbeeld Nederland, België, Duitsland, VK,
VS, wereldwijd)": leg vast als `region`

**V4**: "Wat is het volledige pad naar je marketingdatabestand? (CSV of Parquet, per week, met een
datumkolom en een kolom met de target of verkoop)": leg vast als `data_path`

**V5**: "Wat betekent '1 verkoop' in je data? Bijvoorbeeld: '1 verkochte polis', '1 nieuwe
abonnee', '€1 omzet', '1 lead', '1 verkocht product'. Dit bepaalt hoe we de efficiëntie van
marketing rapporteren." Leid uit het antwoord af:
  - `target_unit.kind`: noemt het antwoord '€', '$', '£', 'EUR', 'USD', 'GBP', 'SEK', 'omzet',
    'revenue', 'euro', 'dollar' → `monetary`; noemt het 'polis', 'policy', 'abonnement',
    'aanmelding', 'signup', 'lead', 'installatie', 'registratie', 'aanvraag' → `acquisition`;
    anders → `volume`
  - `target_unit.label`: het belangrijkste zelfstandig naamwoord (bijvoorbeeld 'polis', 'EUR', 'lead', 'product')
  - `target_unit.currency_code`: bij monetary de ISO 4217-code als die af te leiden is (EUR, USD,
    GBP, SEK); anders null

## Stap 4: Laad en bekijk het databestand

Draai het volgende stukje Python. Vervang `PATH` door het echte `data_path` uit V4 en kies
`.read_csv` of `.read_parquet` op basis van de extensie:

```python
import pandas as pd
path = 'PATH'
df = pd.read_csv(path) if path.endswith('.csv') else pd.read_parquet(path)
print('columns:', list(df.columns))
print('rows:', len(df))
print('sample date range:', df.iloc[0, 0], 'to', df.iloc[-1, 0])
```

Bestaat het bestand niet of gaat het fout, noteer dat dan en ga door met `data_path` zoals
opgegeven: de audit vangt de problemen later op.

Herken in de lijst met kolommen:
- Kolommen met 'spend', 'cost', 'kosten', 'budget', 'investment', 'media' → waarschijnlijk kanaalkolommen
- Een kolom die op een datum lijkt (date, datum, week, period, periode, ds, time) → `date_column`
  (standaard: de eerste datumachtige kolom, anders `'date'`)
- Een kolom die past bij 'sales', 'verkoop', 'revenue', 'omzet', 'conversions', 'orders', 'y',
  'target', 'kpi' → `target_column` (standaard: `'y'`)

## Stap 5: Schrijf spec.yaml

Schrijf `./mmm-workspace/spec.yaml` met precies deze opbouw, met alle gevonden waarden ingevuld.
Gebruik `null` (zonder aanhalingstekens) voor ontbrekende optionele waarden en `""` voor lege
tekst.

```yaml
version: "1"
mmm_type: greenfield
company_name: <Q1 answer>
industry: <Q2 answer>
region: <Q3 answer>
data_path: <Q4 answer>
date_column: <detected or 'date'>
target_column: <detected or 'y'>
target_unit:
  kind: <inferred from Q5>
  label: <inferred label>
  currency_code: <if monetary, else null>
  value_per_unit: null
channels:
  - column: <channel_column_1>
    label: ""
    channel_type: null
    is_active: true
  # ... one entry per detected channel column
controls: []
granularity: weekly
seasonality:
  yearly_fourier_modes: 8
  explicit_holiday_column: null
  expected_peaks: []
geo:
  is_panel: false
  geo_column: null
  geos: []
brownfield: null
notes: "Created by /mmm-intake-kort"
```

Zijn er geen kanaalkolommen gevonden, schrijf dan `channels: []`.

## Stap 6: Bevestigen

Zeg tegen de gebruiker:

> ✅ spec.yaml is geschreven naar `./mmm-workspace/spec.yaml`
>
> **Gevonden**: X kanalen, datumkolom: `<col>`, target: `<col>` (`<label>`)
>
> **Volgende stappen:**
> - Draai `/mmm-data-analyseren` om je dataset te controleren
> - Draai `/mmm-stuurvariabelen-voorstellen` voor voorstellen voor externe factoren
> - Draai `/mmm-priors-voorstellen` om de Bayesiaanse priors in te stellen
> - Of draai `/mmm-intakegesprek` om meer details in te vullen (seizoen, regio's, brownfield)
