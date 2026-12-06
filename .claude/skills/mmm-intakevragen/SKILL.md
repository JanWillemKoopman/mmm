---
name: mmm-intakevragen
description: |
  Intake voor een MMM-project: de vragen die beantwoord moeten zijn vóór er iets wordt gemodelleerd, en de spec.yaml die eruit komt. Gebruik bij het starten van een nieuw MMM, het hervatten van een onvolledige intake, het bijwerken van een spec, het kiezen van een framework, het vastleggen van kanaalrollen en experimenten, of het beoordelen of een project goed is afgebakend.
---

# MMM-intake

De intake levert `./mmm-workspace/spec.yaml`: de definitie van het project, los van het
framework. Alles daarna (audit, priors, model, rapporten) leest eruit, en dezelfde spec is om te
zetten naar pymc-marketing, Meridian of Robyn.

De intake is geen papierwerk. Drie van de vragen hieronder (de beslissing, de kanaalrollen en de
confounders) bepalen of het uiteindelijke model *klopt*. Al het andere bepaalt hoe precies het
wordt geschat.

```bash
/mmm-intake-kort    # 6 questions, enough to run the audit
/mmm-intakegesprek          # full intake
```

Draai je `/mmm-intakegesprek` opnieuw op een bestaande spec, dan vraagt het alleen naar
ontbrekende of verouderde velden.

---

## Onderdeel 1: De beslissing

Vraag dit eerst, omdat het de antwoorden op al het andere verandert.

1. **Welke beslissing moet dit model ondersteunen?** ("Hoe verdelen we volgend jaar € 12 mln?")
2. **Wie tekent ervoor, en wanneer wordt het budget vastgesteld?**
3. **Wat zou je anders doen, afhankelijk van het antwoord?**
4. **Wie gaat het oneens zijn met de uitkomst, en wat zou die van mening doen veranderen?**

Kan niemand vraag 3 beantwoorden, dan is het project een rapportageoefening. Zeg dat nu, niet in
week tien. Vraag 4 is de moeite waard om hardop te stellen: de meest voorkomende manier waarop een
goed MMM sneuvelt, is dat de eerste presentatie een verrassing is voor de persoon wiens budget het
ter discussie stelt.

Leg ook vast: bedrijf, branche, regio, verdienmodel, eerdere ervaring met MMM (greenfield of
brownfield: zie die skill).

---

## Onderdeel 2: Target

5. **Wat wordt er gemodelleerd?** Omzet, conversies, polissen, aanmeldingen, installaties.
6. **Welk systeem is de bron van waarheid,** en is de definitie in de periode veranderd? Een
   verandering in het meten lijkt precies op een verandering in hoe goed marketing werkt.
7. **Geld, aanwinsten of volume?** Bepaalt overal of je met ROAS of CPA werkt.
8. **Valuta** (bij geld) of **waarde per eenheid** (zo niet, en als die bekend is).
9. **Verandert de waarde per eenheid in de tijd?** Zo ja, noem de kolom: Meridian gebruikt die als
   `revenue_per_kpi`.

```yaml
target_column: policies_sold
target_unit:
  kind: acquisition        # monetary | acquisition | volume
  label: policy
  value_per_unit: 250.0    # optional; enables ROAS alongside CPA
```

---

## Onderdeel 3: Data

10. **Pad, formaat, datumkolom, fijnheid.** Per week, tenzij het effect echt snel is en de data bij
    de bron echt per dag is.
11. **Periode en aantal perioden.** Onder 104 kun je brede intervallen verwachten; onder 52 is een
    MMM niet geschikt zonder geo-panel.
12. **Geo-panel?** Kolomnaam, lijst met regio's, en een bevolkingskolom (Meridian vraagt die). Een
    geo-panel is de goedkoopste manier om statistische power te kopen.
13. **Bekende gaten, uitschieters, trendbreuken.** Herlanceringen, pandemieën, overstap van
    tracking, systeemwijzigingen.

```yaml
data_path: ./data/weekly.csv
date_column: date
granularity: weekly
geo:
  is_panel: true
  geo_column: dma
  population_column: population
```

---

## Onderdeel 4: Kanalen en rollen

Hier ontstaan de meeste fouten in een MMM, en het kost meer tijd dan mensen denken.

**Vraag bij elke kolom wat hij *is*:**

14. **Hebben we een media-eigenaar betaald?** Nee → organisch, of een behandeling die geen media is.
15. **Staat hij voor blootstelling aan reclame?** Nee → een behandeling die geen media is, of een
    control.
16. **Kunnen we kiezen hoeveel we er volgend kwartaal van kopen?** Nee → control; houd hem buiten de
    optimizer.
17. **Wordt hij veroorzaakt door marketing?** (Websitebezoek, brand search, installaties, leads.)
    Ja → het is een mediator, geen kanaal. Zie `mmm-oorzaak-en-gevolg`.

**Daarna, per mediakanaal:**

18. **Spendkolom, en een bereikkolom als die wordt gemeten.** Gebruik bij voorkeur het bereik als
    invoer voor het model, met de spend ernaast: spend alleen haalt duurdere inkoop en meer bereik
    door elkaar.
19. **Zijn bereik en frequentie (reach and frequency) beschikbaar?** Zo ja, en doen video/CTV ertoe,
    dan is Meridian het enige framework dat het modelleert.
20. **Altijd aan, of in flights?** Altijd-aan-kanalen zijn niet te identificeren uit
    waarnemingsdata; markeer ze nu, zodat het rapport dat kan zeggen.
21. **Moeten kanalen worden gesplitst of samengevoegd?** Brand tegenover generic search is de
    waardevolste splitsing. Kanalen die altijd samen bewegen, moeten worden samengevoegd: het model
    kan ze niet scheiden.

```yaml
channels:
  - column: brand_search_spend
    channel_type: sem_brand
    role: paid_media
    funnel_stage: lower
    always_on: true
  - column: tv_grps
    channel_type: tv
    role: paid_media
    spend_column: tv_spend
    exposure_column: tv_grps
    adstock: delayed
  - column: email_sends
    role: organic_media          # no spend => reports will not quote a ROAS
  - column: price_index
    role: non_media_treatment
    expected_sign: negative
```

`classify_channel(column_name)` stelt een soort voor op basis van de naam. Bevestig ze allemaal:
kolomnamen liegen.

---

## Onderdeel 5: Confounders

Een confounder beweegt zowel de spend als de target. Laat je er een weg, dan gaat zijn effect naar
media.

22. **Bewegen prijs of acties?** *Leg dit vast, ook als je verder niets vastlegt.* Het is de meest
    voorkomende oorzaak van een te hoge ROAS in retail en FMCG.
23. **Verandert de distributie?** Aantal winkels, ACV, voorraad.
24. **Activiteit van concurrenten?** Spend, share of voice, acties.
25. **Macro-economie of de categorie?** Consumentenvertrouwen, categorievolume, rente.
26. **Operationele gebeurtenissen?** Storingen, bezorgproblemen, capaciteitsgrenzen.
27. **Bekende kalendermomenten?** Kerst, Black Friday, Ramadan, Golden Week, terug naar school,
    belastingdeadlines. Dat zijn sprongen en horen als vlag in het model, niet als Fourier-orde.
28. **Vorm en sterkte van het seizoen?** Welke weken pieken, welke dalen.

```yaml
controls:
  - column: price_index
    category: pricing
    expected_sign: negative
  - column: competitor_sov
    category: competitive
seasonality:
  yearly_fourier_modes: 6
  holiday_country: GB
```

---

## Onderdeel 6: Experimenten

29. **Is er ooit een kanaal getest?** Geo-holdout, matched market, ghost ads, conversion lift.
30. **Per test: datums, kanaal, extra spend, gemeten lift, en de standaardfout daarvan.**
31. **Kan er tijdens dit project een test draaien?**

Een experiment met een liftwaarde en een standaardfout wordt een likelihood-constraint en doet meer
voor het model dan welke hoeveelheid bijstellen ook. Een experiment met alleen een puntschatting kan
nog steeds een prior voeden.

```yaml
experiments:
  - channel: tv_grps
    design: geo_holdout
    start_date: 2025-03-03
    end_date: 2025-04-14
    spend_during_test: 60000
    lift_absolute: 1500
    lift_se: 400
    source: "20 DMAs, 10 treated"
```

Is het antwoord op 29 "nee", leg dat dan uitdrukkelijk vast. Het is de belangrijkste beperking van
het model, en het hoort in het rapport.

---

## Onderdeel 7: Framework en opbouw

32. **Welk framework?** Zie `mmm-softwarekeuze`. Standaard: Meridian voor geo-panels met RF;
    pymc-marketing voor een eigen opbouw of een log link; Robyn voor landelijke modellen in R.
33. **Optellend of vermenigvuldigend?** Een log link als media en prijs elkaar vermenigvuldigend
    beïnvloeden (alleen pymc-marketing).
34. **Hoe flexibel de baseline is.** Vast intercept, changepoints of veranderlijk in de tijd. Dit is
    de grootste hefboom op het aandeel van media: beslis het, neem niet zomaar de standaard.
35. **Verwachte bijdrage van media.** Een ruwe verwachting vooraf (bijvoorbeeld 20–30%) maakt de
    prior van het intercept zinvol in plaats van willekeurig.

```yaml
framework: pymc-marketing
architecture:
  link: identity
  likelihood: StudentT
  expected_media_contribution: 0.25
trend:
  kind: linear_changepoints
  n_changepoints: 8
```

---

## Onderdeel 8: Validatie en opleveren

36. **Holdout-periode?** Welke datums je apart houdt.
37. **Hoeveel validatie verdient deze beslissing?** Zie `mmm-validatie` §9.
38. **Welke rapporten voor stakeholders zijn nodig?**
39. **Hoe vaak verversen?**

---

## Korte intake

`/mmm-intake-kort` stelt zes vragen en levert een spec die goed genoeg is om de audit te draaien:

1. Bedrijf en branche
2. Pad naar de data
3. Datum- en targetkolom
4. Kanaalkolommen
5. Soort eenheid van de target
6. Greenfield of brownfield

Al het andere krijgt een standaardwaarde. Draai meteen de audit: de bevindingen leveren meestal de
rest van het intakegesprek vanzelf op.

---

## De spec controleren

```python
from mmm_ai.spec import load_spec
spec = load_spec("mmm-workspace/spec.yaml")
spec.channel_columns()        # what enters the media transformation
spec.control_columns()        # controls + non-media treatments
spec.spend_columns()          # only channels that have spend
spec.required_columns()       # everything the data must contain
```

Het schema weigert: een target in geld zonder valuta; een panel zonder regiokolom; een experiment
dat naar een onbekend kanaal verwijst; een experiment zonder lift en zonder ROI.

---

## Hoe een goede intake eruitziet

* Elke kolom heeft een vastgelegde **rol**, bevestigd met de klant in plaats van afgeleid.
* Prijs en distributie zitten erin, of hun ontbreken is een vastgelegde beslissing.
* Bekende experimenten staan in de spec met hun standaardfouten.
* De specificatie van de baseline is een keuze, geen standaard.
* De beslissing die het model ondersteunt, is opgeschreven, met een naam erbij.

Een intake die een ochtend kost en een fout model voorkomt, is de best bestede tijd van het project.
