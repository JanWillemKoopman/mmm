---
description: Volledige intake voor een MMM-project (ongeveer 25 vragen). Maakt of werkt ./mmm-workspace/spec.yaml bij. Gaat over bedrijf, target, kanalen, seizoen, controls, greenfield/brownfield en meerdere regio's. Draai /mmm-intake-kort voor de snelle versie met 5 vragen.
---

# Volledig MMM-intakegesprek

Je doet de volledige intake voor een MMM-project. Die behandelt alles wat je over het project moet
weten om een goed Marketing Mix Model in te stellen. Stel de vragen **één onderdeel tegelijk**.
Vat na elk onderdeel samen wat is vastgelegd, voordat je naar het volgende gaat.

## Vooraf

1. Kijk of `./mmm-workspace/spec.yaml` bestaat. Zo ja:
   - Laad hem en laat een samenvatting zien van wat al is ingevuld.
   - Zeg tegen de gebruiker: "Ik werk de bestaande spec bij met je nieuwe antwoorden. Druk op
     Enter om door te gaan, of typ 'opnieuw beginnen' om hem te overschrijven."
   - Zegt de gebruiker 'opnieuw beginnen', begin dan vanaf nul; voeg anders de nieuwe antwoorden
     samen met de bestaande spec.

2. Maak de workspace: `mkdir -p ./mmm-workspace`

---

## Onderdeel A: Bedrijf en zakelijke context

Stel deze vragen één voor één:

**A1**: "Hoe heet het bedrijf?"

**A2**: "In welke branche zit het bedrijf? (Bijvoorbeeld: verzekeringen, retail, SaaS, auto's,
FMCG, telecom, financiële diensten, energie, zorg, anders)"

**A3**: "Wat is de belangrijkste markt of regio? (bijvoorbeeld Nederland, Benelux, Duitsland, VK,
VS, wereldwijd)"

**A4**: "Is dit model voor het hele bedrijf, een bepaald merk, een productlijn of een marktsegment?
Beschrijf het kort."
→ Leg vast als `scope` in de spec.

**A5 (alleen als context: niet letterlijk in spec.yaml, wel gebruiken voor adviezen)**: "Heeft het
bedrijf een sterk seizoenspatroon? Zo ja, beschrijf het. (Bijvoorbeeld: piek rond de feestdagen in
Q4, zomerpiek, ritme van het schooljaar, geen sterk seizoen)"
→ Haal de genoemde pieken eruit (bijvoorbeeld 'Kerst', 'Black Friday', 'Zomer') en leg ze vast in
`seasonality.expected_peaks`.

Vat na onderdeel A samen:
> ✓ Vastgelegd: bedrijf=[name], branche=[industry], regio=[region], reikwijdte=[scope]

---

## Onderdeel B: Target en verkoop

**B1**: "Wat is het volledige pad naar je marketingdatabestand? (CSV of Parquet)"

Probeer na het pad de kolomnamen en het aantal rijen te lezen met:

```python
import pandas as pd, sys
path = 'PATH'
df = pd.read_csv(path) if path.endswith('.csv') else pd.read_parquet(path)
print('Columns:', list(df.columns))
print('Rows:', len(df))
print('First date:', df.iloc[0, 0], '| Last date:', df.iloc[-1, 0])
```

Laat de gebruiker de lijst met kolommen zien. Lukt het lezen niet, ga dan toch door: de data-audit
laat de fout later zien.

**B2**: "Welke kolom is je target (wat het model gaat voorspellen)? [Laat de gevonden opties uit
de kolomlijst zien]"
→ `target_column`

**B3**: "Wat betekent 1 eenheid van je target? Bijvoorbeeld: '1 verkochte polis', '€1 omzet',
'1 app-installatie', '1 gekwalificeerde lead'. Wees precies: dit bepaalt hoe we het rendement
berekenen."
→ Leid af:
  - `target_unit.kind`: noemt '€', '$', '£', 'EUR', 'USD', 'GBP', 'SEK', 'omzet', 'revenue',
    'euro', 'dollar' → `monetary`; noemt 'polis', 'policy', 'abonnement', 'aanmelding', 'signup',
    'lead', 'installatie', 'registratie', 'aanvraag' → `acquisition`; anders → `volume`
  - `target_unit.label`: het belangrijkste zelfstandig naamwoord (bijvoorbeeld 'polis', 'EUR', 'lead', 'product')
  - `target_unit.currency_code`: bij monetary de ISO 4217-code afleiden (EUR, USD, GBP, SEK); anders null

**B4 (alleen vragen als target_unit.kind 'acquisition' of 'volume' is)**: "Optioneel: wat is
ongeveer de waarde in geld van 1 [label]? (bijvoorbeeld 'een polis is gemiddeld € 250 waard',
'een gemiddelde bestelling is € 85'). Geef een getal, of druk op Enter om over te slaan."
→ `target_unit.value_per_unit`: haal het getal eruit; null als het is overgeslagen.

**B5**: "Hoe heet je datumkolom? [laat de gevonden datumachtige kolommen zien]"
→ `date_column`

Vat na onderdeel B de gevonden eigenschappen van de data samen (rijen, periode, targetkolom,
eenheid van de target).

---

## Onderdeel C: Marketingkanalen

Laat de kolomlijst uit B1 opnieuw zien, en markeer kolommen met 'spend', 'cost', 'kosten',
'budget', 'investment' of 'media' als waarschijnlijke kanalen.

**C1**: "Welke kolommen zijn je marketingkanalen (spend of investering)? Noem de kolomnamen, of zeg
'alle spendkolommen'. Ik heb de waarschijnlijke kandidaten hierboven gemarkeerd."
→ Bouw de lijst `channels` uit de bevestigde kolommen.

**C2**: "Welke korte, leesbare naam wil je per kanaal? (bijvoorbeeld 'spend_sem' → 'Betaald zoeken
/ SEM', 'spend_fb' → 'Meta / Facebook'). Noem ze kort, of zeg 'kolomnamen gebruiken'."
→ Zet `channels[i].label` per kanaal.

**C3**: "Hangen kanalen met elkaar samen, of staan ze altijd tegelijk aan? (Dat raakt de
collinearity van het model: bijvoorbeeld Facebook en Instagram die altijd samen lopen.)"
→ Voeg een notitie toe aan het veld `notes`; de data-audit meldt de VIF vanzelf.

**C4**: "Zijn er kanalen die je UIT dit model wilt laten? (bijvoorbeeld een kanaal dat pas 2 maanden
geleden is gestart en te weinig waarnemingen heeft)"
→ Zet `is_active: false` voor uitgesloten kanalen.

**C5**: "Bevat je data meerdere regio's (bijvoorbeeld landen of provincies) als aparte rijen? Zo ja,
welke kolom geeft de regio aan?"
→ Zet `geo.is_panel` (true/false), `geo.geo_column` (kolomnaam of null), `geo.geos` (lijst met
unieke regio's als die uit de data te lezen is, anders []).

Vat na onderdeel C de bevestigde kanalen en de regio-opzet samen.

---

## Onderdeel D: Seizoen en gebeurtenissen

**D1**: "Heb je al kolommen in je data die feestdagen, acties of gebeurtenissen aangeven? Zo ja,
noem de kolomnamen. Zo nee, zeg 'geen'."
→ Zet `seasonality.explicit_holiday_column` op de kolomnaam als er precies één is; zijn het er
meer, leg dan de eerste vast en voeg een notitie toe.

**D2**: "Wat zijn de grootste pieken of dalen per seizoen in je bedrijf? (bijvoorbeeld 'Black
Friday / Cyber Monday', 'Kerst', 'Zomervakantie', 'Rustige januari', 'Terug naar school')"
→ Voeg toe aan `seasonality.expected_peaks` (samen met de pieken uit A5).

**D3**: "Waren er grote gebeurtenissen die het bedrijf in de dataperiode hebben geraakt?
(bijvoorbeeld COVID-lockdowns, een grote nieuwe concurrent, een herlancering van een product, een
grote merkcampagne die anders was dan de rest)"
→ Voeg een beschrijvende notitie toe aan het veld `notes`. De controls-engine stelt hier
dummyvariabelen voor voor.

Vat na onderdeel D de instellingen voor het seizoen samen.

---

## Onderdeel E: Greenfield of brownfield

**E1**: "Is dit een helemaal nieuw MMM (je hebt er voor deze dataset nog nooit een gebouwd), of
verbeter of vervang je een bestaand model?"
→ Nieuw: `mmm_type: greenfield`, zet `brownfield: null`.
→ Verbeteren: `mmm_type: brownfield`, ga door naar E2–E3.

Bij brownfield:

**E2**: "Heb je een bestaand gefit model waarop we kunnen voortbouwen? (Een InferenceData-bestand
`.nc` uit een eerdere pymc-marketing-run, of een model_config-dict.) Geef het pad, of zeg 'nee'."
→ `brownfield.idata_path` (null bij 'nee')

**E3**: "Zijn er bekende problemen met het vorige model? (bijvoorbeeld 'de ROAS van tv lijkt te
hoog', 'het model overfitte', 'de priors waren te smal', 'de toewijzing aan digitaal was niet
aannemelijk')"
→ `brownfield.notes`

---

## Onderdeel F: Controleren en wegschrijven

Laat de gebruiker een voorbeeld zien van de volledige spec die wordt geschreven:

```
Here is your MMM spec summary:

  Company:   [company_name] | Industry: [industry] | Region: [region]
  Scope:     [scope]
  Data:      [data_path] ([rows] rows, [date_range])
  Target:    [target_column] (1 [label] = ...)
  Channels:  [channel count] — [label list]
  Controls:  [controls count] (to be populated by /mmm-stuurvariabelen-voorstellen)
  Seasonality peaks: [expected_peaks list]
  Geo:       Single market / Panel ([geo_col])
  Type:      Greenfield / Brownfield
```

Schrijf deze samenvatting voor de gebruiker in het Nederlands.

Vraag: "Klopt dit? Typ 'ja' om op te slaan, of beschrijf wat er anders moet."

Verwerk de correcties van de gebruiker en schrijf daarna `./mmm-workspace/spec.yaml` met deze
opbouw:

```yaml
version: "1"
mmm_type: <greenfield or brownfield>
company_name: <A1>
industry: <A2>
region: <A3>
scope: <A4>
data_path: <B1>
date_column: <B5>
target_column: <B2>
target_unit:
  kind: <inferred from B3>
  label: <inferred from B3>
  currency_code: <if monetary, else null>
  value_per_unit: <B4 or null>
channels:
  - column: <column_name>
    label: <human label>
    channel_type: null
    is_active: true
  # one entry per confirmed channel
controls: []
granularity: weekly
seasonality:
  yearly_fourier_modes: 8
  explicit_holiday_column: <D1 or null>
  expected_peaks: <list from A5 + D2>
geo:
  is_panel: <C5>
  geo_column: <C5 or null>
  geos: <list or []>
brownfield: <null, or object with idata_path and notes>
notes: "<any structural event notes from D3 and collinearity notes from C3>"
```

Na het schrijven:

> ✅ De volledige spec staat in `./mmm-workspace/spec.yaml`
>
> **Aanbevolen volgende stappen, op volgorde:**
> 1. `/mmm-data-analyseren`: automatische controle van de datakwaliteit
> 2. `/mmm-stuurvariabelen-voorstellen`: voorstellen voor externe factoren en controls
> 3. `/mmm-priors-voorstellen`: voorstellen voor de Bayesiaanse priors per kanaal
> 4. `/mmm-model-bouwen`: de instelling van het model maken
> 5. `/mmm-model-doorrekenen`: prior predictive check en het model fitten
> 6. `/mmm-model-controleren`: convergence, overfitting en aannemelijkheid van de toewijzing controleren
> 7. `/mmm-model-verbeteren`: het verbetertoernooi draaien
> 8. `/mmm-rapporten cmo|cfo|mops|ds`: rapporten voor stakeholders maken
