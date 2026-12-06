---
name: mmm-rapporteren
description: |
  Sjablonen en inhoudelijke richtlijnen voor MMM-rapporten per doelgroep. Gebruik bij het maken of beoordelen van rapporten voor CMO, CFO, Marketing Ops of Data Science, of bij het uitleggen wat elk rapport moet bevatten en hoe je de uitkomsten per doelgroep inkadert.
---

# MMM-rapporten voor stakeholders

## Vóór elke keuze over de inkadering

Zeven dingen gelden voor elke doelgroep. Ze maken het verschil tussen een rapport dat kritiek
overleeft en een rapport dat in de zaal uit elkaar wordt gehaald.

1. **Lees eerst de baseline.** Negatief, onder ongeveer 30% of boven ongeveer 95% van de target
   betekent dat de decompositie stuk is en geen enkel kanaalgetal te melden is. Zeg dat, in plaats
   van ze toch te melden.
2. **Gebruik incrementaliteit via een tegenfeitelijk scenario**
   (`mmm.incrementality.contribution_over_spend`), niet bijdrage ÷ spend. Dat respecteert de link
   function en telt carryover buiten de periode mee.
3. **Organische kanalen hebben geen ROAS.** Geen spend, geen noemer. Meld extra eenheden per
   duizend verzendingen.
4. **Gemiddelde ROAS is geen marginale ROAS.** Elk budgetadvies is een marginale vraag, en op een
   holle curve ligt marginaal altijd lager.
5. **Elk getal heeft een marge.** `P(ROAS > 1)` is vaak nuttiger dan een puntschatting, omdat het
   de beslissing direct beantwoordt.
6. **Houd gemeten en afgeleid uit elkaar.** Gekalibreerde kanalen verdienen in het deck meer
   vertrouwen dan kanalen die het model afleidde uit variatie in het verleden.
7. **De ROAS uit een MMM is incrementeel** en niet te vergelijken met de last-click-ROAS van een
   platform. Zeg waarom, voordat iemand anders het vraagt.


## Uitgangspunt van de rapporten

Elke doelgroep heeft andere inhoud nodig, op een ander niveau. Hetzelfde onderliggende model levert
vier verschillende documenten.

**Regel**: meld nooit alleen posterior-gemiddelden. Laat altijd credible intervals zien (80% of 90%
HDI). Onzekerheid is geen fout maar een eigenschap: ze voorkomt te zelfverzekerde budgetbeslissingen.

## CMO-rapport

**Voor wie**: Chief Marketing Officer, VP Marketing  
**Doel**: antwoord op "Werkt onze marketing, en waar moeten we ons op richten?"  
**Toon**: gewone taal, zo min mogelijk statistiek  

**Inhoud**:
1. Samenvatting voor de directie (3 zinnen: wat werkte, wat niet, het belangrijkste advies)
2. Tabel met de bijdrage per kanaal (% van de extra target dat aan elk kanaal toe te schrijven is)
3. Top 3 kanalen om meer in te investeren (nog ruimte tot het plafond? efficiënter dan de mediaan?)
4. Onderste 3 kanalen om te herzien (oververzadigd? lage ROAS of hoge CPA?)
5. Opmerking over de zekerheid (hoog/gemiddeld/laag, op basis van convergence en CV R²)

**Hoe je de belangrijkste maat formuleert**:
- Target in geld: "Kanaal X leverde €Y mln extra omzet op (80%-interval: €X mln–€Z mln)"
- Target in aanwinsten: "Kanaal X leverde N extra polissen op (80%-interval: N1–N2)"

## CFO-rapport

**Voor wie**: Chief Financial Officer, financieel directeur  
**Doel**: antwoord op "Wat levert onze investering in marketing financieel op?"  
**Toon**: getallen eerst, onzekerheid uitgedrukt in getallen  

**Inhoud**:
1. Totale spend tegenover totale extra opbrengst (met 80% credible interval)
2. Tabel met CPA of ROAS per kanaal (hangt af van `target_unit.kind`)
3. Rangorde op efficiëntie (beste tot slechtste ROAS/CPA)
4. Gevoeligheid: "Als we kanaal X met 20% verlagen, dalen de extra eenheden met ongeveer N"

**Inkadering naar de eenheid van de target**:
```
Monetary target (kind=monetary):
  → ROAS = incremental_revenue / spend
  → "Channel X: ROAS 4.2x (80% CI: 3.1x–5.6x)"

Acquisition target (kind=acquisition), no value_per_unit:
  → CPA only = spend / incremental_units
  → "Channel X: CPA £42/policy (80% CI: £31–£58)"

Acquisition target WITH value_per_unit=250:
  → CPA + revenue-equivalent ROAS
  → "Channel X: CPA £42/policy, implying ROAS 5.9x at £250/policy value"
```

## Rapport voor Marketing Ops

**Voor wie**: manager Marketing Operations, kanaalverantwoordelijken  
**Doel**: antwoord op "Waar geven we precies te veel of te weinig uit, en hoeveel?"  
**Toon**: direct bruikbaar, kanaal voor kanaal  

**Inhoud**:
1. Saturation per kanaal (onder, bij of boven het verzadigingspunt)
2. Huidige spend tegenover de geschatte optimale spend per kanaal
3. Geschatte winst in eenheden door herverdelen
4. Buigpunten van de responscurve (waar zit de knik?)
5. Adstock-profielen (hoe lang houdt het effect van elk kanaal aan?)

**Hoe je saturation leest**:
- Onder 30% saturation → veel ruimte, efficiënt om de spend te verhogen
- 30–70% saturation → de meeropbrengst begint af te nemen, gemiddelde efficiëntie
- Boven 70% saturation → sterk afnemende meeropbrengst, overweeg herverdelen

## Data Science-rapport

**Voor wie**: data scientists, analytics engineers, beoordelaars van het model  
**Doel**: antwoord op "Is dit model te vertrouwen en te herhalen?"  
**Toon**: technisch, volledig, niets mooier maken dan het is  

**Inhoud**:
1. Specificatie van het model (soort adstock + l_max, soort saturation, Fourier-modes, lijst met controls)
2. Instelling van de sampler (draws, tune, chains, target_accept)
3. Samenvatting van de convergence (hoogste rhat, laagste ESS, divergences)
4. Fit-metrics (R² in-sample, MAPE, CV R², overfit gap)
5. Audit van de priors (zijn parameters naar de grenzen van de prior getrokken? Dat wijst op te smalle priors)
6. Signalen over de aannemelijkheid van de toewijzing (een kanaal > 60% bijdrage? een negatieve ROAS?)
7. Gegevens om te herhalen (run-ID, tijdstip, versie van pymc-marketing, random seed als die is gezet)

## Koppeling met de library

```python
from mmm_ai.reports.cmo import generate_cmo_report
from mmm_ai.reports.cfo import generate_cfo_report
from mmm_ai.reports.mops import generate_mops_report
from mmm_ai.reports.ds import generate_ds_report

# All return Markdown string and write to mmm-workspace/reports/<persona>.md
report_md = generate_cmo_report(spec, run_id, metrics, diagnostics, channel_contributions, base=".")
```

Draai het met het slash-commando: `/mmm-rapporten` (maakt alle vier de rapporten)
