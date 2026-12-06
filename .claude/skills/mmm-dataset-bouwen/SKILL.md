---
name: mmm-dataset-bouwen
description: |
  De MMM-dataset bouwen: data verzamelen, koppelen, samenvoegen, omgaan met ontbrekende data, valuta en inflatie, boekhoudkalenders, campagnes indelen bij kanalen, uitschieters en herhaalbare pijplijnen. Gebruik bij het samenstellen van data uit exports van platforms en financiële systemen, de keuze hoe je gaten vult, de keuze tussen dag en week, het afstemmen van spend op leverdatums, het koppelen van campagnenamen aan kanalen, of als de audit onmogelijke kosten, gaten, dubbele rijen of een niet-rechthoekig panel meldt.
---

# Data-engineering voor een MMM

De dataset is het hele wereldbeeld van het model. Zestig tot tachtig procent van de tijd in een
MMM-project gaat hierheen, en de fouten zijn stil: niets geeft een foutmelding, het model fit, en het
antwoord is fout op een manier die geen diagnose vangt.

Het leidende principe: **elke bewerking is een bewering over wat er gebeurde.** `fillna(0)` beweert
dat er geen spend was. Middelen bij samenvoegen beweert dat een variabele een verhouding is. Een
uitschieter verwijderen beweert dat die nooit gebeurde. Maak elke bewering expliciet, leg hem vast, en
zorg dat je hem kunt verdedigen.

---

## 1. De vorm van het doel

Eén rij per periode, per paneleenheid:

| date | geo | target | ch1_spend | ch1_impressions | ... | price | distribution | population |
|---|---|---|---|---|---|---|---|---|

Eisen die elk framework deelt:

* **Volledig.** Elke periode aanwezig, geen gaten. Adstock rekent over opeenvolgende posities, dus een
  ontbrekende week maakt de carryover stilletjes korter voor alles erna.
* **Rechthoekig** (panel). Elke cel (geo, periode) bestaat. De panelmodellen van Meridian en
  pymc-marketing vereisen het allebei, en geen van beide vult voor je in.
* **Eén rij per sleutel.** Dubbele rijen tellen spend en target dubbel.
* **Numeriek.** Valutatekens, scheidingstekens voor duizendtallen en `"NULL"`-teksten maken van
  kolommen objecten, en een slordige `to_numeric(errors="coerce")` maakt er nullen van.

---

## 2. Detailniveau

| | Dag | **Week** | Maand |
|---|---|---|---|
| Waarnemingen in 2 jaar | 730 | 104 | 24 |
| Ruis per weekdag | overheerst | uitgemiddeld | uitgemiddeld |
| Resolutie van carryover | hoog | voldoende | slecht |
| Past bij mediaplanning | zelden | meestal | soms |
| Beschikbaarheid van data | wisselend | goed | goed |

**Week is voor de meeste MMM's goed.** Dagdata wordt overheerst door effecten per weekdag en door het
feit dat de meeste media per week worden ingekocht en gemeld; de extra rijen betaal je in ruis en in
parameters per weekdag. Maand geeft 24 waarnemingen voor een model met 30+ parameters: carryover is
dan helemaal niet aan te wijzen.

Gebruik dag alleen als de respons echt snel is (app-installaties, flitsacties) *en* de data bij de
bron echt per dag is. Maanddata naar weken omzetten door te delen door 4,3 verzint variatie en is
erger dan per maand modelleren.

**De definitie van de week moet in elke bron gelijk zijn.** Een week die op maandag begint in de
media-export en op zondag in het verkoopextract verschuift de spend een dag ten opzichte van de
verkoop, en dat ziet eruit als een schijnbare vertraging.

---

## 3. Regels voor samenvoegen

Bij het samenvoegen van periodes hangt de regel af van wat de variabele *is*, niet van het datatype:

| Soort | Regel | Voorbeelden |
|---|---|---|
| **Stroom** | optellen | spend, impressions, clicks, verkoop, conversies |
| **Toestand** | gemiddelde of laatste | prijs, distributie, aantal winkels, ACV |
| **Verhouding** | gemiddelde, liefst gewogen | frequentie, conversieratio, CPM |
| **Bevolking** | gemiddelde of laatste | bevolking per geo |

Een prijsindex optellen geeft een getal zonder betekenis, en niets verderop merkt het.
`mmm_ai.data_prep.infer_aggregation()` leidt de regel af uit de rollen in de spec, en
`aggregate_to_period()` meldt welke kolommen het optelde en welke het middelde, zodat je kunt
controleren.

Gewogen verhoudingen zijn de moeite waard waar het telt: de gemiddelde frequentie over een periode
hoort te worden gewogen naar reach, niet naar periode.

---

## 4. Bronnen koppelen

Een gebruikelijke opbouw koppelt: exports van platforms (Meta, Google, TikTok, DSP's), plannen van
bureaus (TV, buitenreclame, radio, print), werkelijke cijfers van finance, verkoop- of CRM-data,
feeds voor prijs en distributie, weer, macroreeksen, monitoring van concurrenten.

**Spend hoort van finance te komen, niet van platforms.** De spend die platforms melden is zonder
bureaukosten, adserving en productie, en wordt op wisselende momenten na aftrek van creditnota's
gemeld. Finance is het bedrag dat het bedrijf echt uitgaf; gebruik platforms voor leveringsmaten en
finance voor kosten.

**Stem af op levering, niet op facturatie.** De drie dateringsproblemen, van vaak naar minder vaak:

* *Factuurdatum*: een TV-factuur van de 30e voor een campagne die de hele maand liep, stopt een maand
  blootstelling in één week.
* *Boekingsdatum*: buitenreclame wordt maanden voor de blootstelling gecontracteerd.
* *Toerekening*: sponsoring gelijk verdeeld over een contractjaar, los van wanneer iemand iets zag.

Modelleer voor alles wat wordt toegerekend of gecontracteerd de *blootstelling* (uitzenddatums,
datums van evenementen, geleverde impressies), niet het geld.

**Tijdzones.** Platformdata wordt vaak gemeld in de tijdzone van het account, verkoop in die van de
markt. Per week maakt dat zelden uit; per dag verschuift het alles een dag.

---

## 5. Campagnes indelen bij kanalen

Campagnenamen zijn de koppelsleutel die niemand heeft ontworpen. Deel ze vast in volgens regels, en
houd versies bij van de indeling:

```
campaign_name -> platform -> channel -> funnel_stage -> role
"UK_BRAND_YT_Q1_AwarenessMasthead" -> YouTube -> ctv -> upper -> paid_media
"UK_PERF_GAds_Brand_Exact"         -> Google  -> sem_brand -> lower -> paid_media
```

Regels die herwerk besparen:

* Houd de indeling in een bestand met versies, niet in een notebook. Elke verversing moet de
  verdeling van vorig kwartaal kunnen herhalen.
* Deel tegelijk met het kanaal ook de `role` in (paid / organisch / niet-media-behandeling): de rol
  bepaalt of een ROAS überhaupt bestaat.
* Stuur spend die niet is ingedeeld naar een expliciet kanaal `other` in plaats van die weg te laten.
  Weggelaten spend wordt onverklaarde variatie in de target die naar het overgebleven toe gaat.
* Stem de totalen bij elke verversing af met finance. Een verschil van 3% is een wijziging in de
  indeling waar niemand je over vertelde.

---

## 6. Ontbrekende data

**Stel de oorzaak vast voordat je invult.** Waarom de waarde ontbreekt, bepaalt wat je doet:

| Situatie | Wat het betekent | Invullen |
|---|---|---|
| Geen spend in die periode | Echt nul | `0` |
| Feed niet ontvangen | De waarde bestaat, wij hebben hem niet | Bijvullen uit de bron; anders `interpolate` of NaN laten |
| Kanaal halverwege gestart | Bestond nog niet | `0` vóór de start; overweeg de reeks later te laten beginnen |
| Kanaal afgebouwd | Gestopt | `0` daarna; kijk of er een structurele breuk is |
| Prijs/distributie niet gemeld | De toestand bleef zo | `ffill` |
| Target ontbreekt | Periode onbruikbaar | `drop`: vul een target nooit in |

Nooit zomaar alles `fillna(0)`. Een ontbrekende target op nul zetten verzint een periode zonder
verkoop; een ontbrekende prijs op nul zetten verzint een weggeefactie.

```python
from mmm_ai.data_prep import suggest_imputation, impute, prepare_dataset

strategies = suggest_imputation(spec, df)   # proposal from declared roles
strategies["competitor_spend"] = "interpolate"
df, report = prepare_dataset(spec, df=df, impute_strategies=strategies)
print(report.to_markdown())                  # every change, and every judgement call
```

**Invullen met de mediaan is een laatste redmiddel.** Het krimpt de variatie die het model nodig heeft
en trekt de coëfficiënt van die variabele naar nul. Heeft een kanaal voor 20% van zijn historie
invulling met de mediaan nodig, dan is het niet klaar om te modelleren.

**Een kanaal met een korte historie** (gestart na 6 maanden in een venster van 2 jaar) heeft alleen
die maanden aan informatie. De rest met nullen vullen is juist, maar maakt geen informatie: verwacht
een brede posterior en zeg dat.

---

## 7. Geld: valuta en inflatie

**Valuta.** Reken om tegen de koers die gold toen het geld werd uitgegeven, niet tegen die van vandaag.
Een vaste koers achteraf haalt echte variatie in lokale koopkracht weg; een koers per periode op een
target die in een andere valuta is gemeten, voegt variatie toe die geen kanaal veroorzaakte. Reken
zowel spend als een target in geld om, of geen van beide.

**Inflatie.** Over drie jaar kan inflatie alleen al late spend 15% groter laten lijken bij dezelfde
levering. Het model leest dat als meer media. Corrigeer spend en een target in geld met dezelfde
index, naar dezelfde basis: één kant corrigeren maakt een trend.

Inflatie van mediakosten is geen algemene inflatie. CPM's in een categorie met veel concurrentie
kunnen veel sneller stijgen dan de CPI, en dat is het sterkste argument om waar het kan op impressions
te modelleren in plaats van op spend.

```python
from mmm_ai.data_prep import deflate, convert_currency
df = deflate(df, ["tv_spend", "revenue"], cpi_series, base_period=df.index[-1])
```

---

## 8. Kalenders

**Boekhoudkundig of kalender.** Rapporteert het bedrijf volgens een 4-4-5-boekhoudkalender, dan kan de
target per boekhoudweek zijn samengevoegd terwijl media per ISO-week rapporteren. Kies er één en zet
alles daarnaar om.

**ISO-weken** hebben ongeveer elke 5–6 jaar een jaar met 53 weken. Een jaarlijkse Fourier-term gaat uit
van 52; de extra week geeft een kleine faseverschuiving die over een lange reeks optelt.

**Feestdagen verschuiven.** Pasen verschuift tot vijf weken; de ramadan schuift ~11 dagen per jaar;
Chinees Nieuwjaar beweegt binnen januari–februari. Jaar op jaar vergelijken op vaste weeknummers is
voor alle drie fout. Gebruik expliciete vlaggen voor gebeurtenissen op de echte datum.

```python
from mmm_ai.data_prep import add_calendar_features, add_event_flags
df = add_calendar_features(df, "date", country="GB")
df = add_event_flags(df, "date", {
    "black_friday": ("2024-11-25", "2024-12-02"),
    "site_migration": ("2025-02-10", "2025-02-24"),
})
```

---

## 9. Uitschieters en structurele breuken

**Markeer, verwijder niet.** Een piek is een datapunt met een verklaring erbij; verwijderen gooit de
waarneming en de verklaring allebei weg. Uitschieters verwijderen trekt het model ook naar het gewone,
precies de situatie waar een budgetoptimizer van weg zal duwen.

| Oorzaak | Behandeling |
|---|---|
| Datafout (dubbel geladen, verkeerde eenheden) | Oplossen bij de bron |
| Eenmalige gebeurtenis (concurrent weg, viraal moment) | Vlag voor de gebeurtenis |
| Actie | Variabele voor prijs/actie |
| Uitverkocht | Control voor beschikbaarheid |
| Echt zware staart | StudentT-likelihood, `nu` ≈ 3–5 |

**Structurele breuken**: een herlancering, een prijsherziening, een pandemie, een wijziging in de
meting (invoering van consent mode, iOS 14, een migratie van tracking). Opties: een indicator voor de
periode, de reeks splitsen, of een intercept die in de tijd varieert. Een breuk die niet is
gemodelleerd, wordt toegeschreven aan wat tegelijk bewoog.

Wijzigingen in de meting zijn de stiekeme: een wijziging in hoe conversies worden geteld, ziet er
precies zo uit als een wijziging in hoe goed marketing werkt.

---

## 10. Geo-panels

Het sterkste argument voor een geo-panel is rekenkunde: 50 geo's × 104 weken is 5.200 waarnemingen
tegenover 104 landelijke, en verschillen in mediadruk tussen regio's zijn informatie die landelijk
optellen vernietigt.

Eisen: een rechthoekig raster; een bevolkingskolom (Meridian vereist die, en hij maakt schalen per
inwoner mogelijk); geo's klein genoeg om in mediadruk te verschillen maar groot genoeg voor een
stabiele target; een vastgelegde kijk op overloop tussen aangrenzende geo's.

Let op: landelijke inkoop die niet per geo is te verdelen (verdeel naar bevolking en markeer de
aanname); geo's waarvan de target vooral uit nullen bestaat; en één overheersende geo die de hele
schatting draagt.

---

## 11. Herhaalbaarheid

Iedereen moet de exacte dataset waarop een model is gefit opnieuw kunnen bouwen.

* **Ruwe extracten met versies.** Bewaar ze; platforms passen de historie aan.
* **Een vaste pijplijn.** Dezelfde invoer, dezelfde uitvoer, elke keer. Geen handwerk.
* **Een vingerafdruk van de modeldata.** `mmm_ai.fit_runner.data_fingerprint()` maakt er een hash van
  en bewaart die in `metrics.json`, zodat een run altijd aan zijn invoer te koppelen is.
* **Leg de versies van libraries vast.** `environment_metadata()` legt pymc-marketing, PyMC, ArviZ,
  NumPy en pandas vast: genoeg om te verklaren waarom een herhaling afwijkt.
* **Houd versies bij van de kanaalindeling**, naast de code.
* **Ververstempo**: draai de audit bij elke verversing, niet alleen de eerste keer. Nieuwe data brengt
  nieuwe gaten, nieuwe campagnes en nieuwe gemiste indelingen.

---

## 12. Checklist vooraf

```
Shape
  [ ] One row per (date[, geo]); no duplicates
  [ ] Every period present between first and last
  [ ] Panel rectangular
  [ ] Declared granularity matches observed row spacing

Integrity
  [ ] No negative spend
  [ ] Missing values diagnosed, not blanket-filled
  [ ] Target has no invented values
  [ ] Numeric columns are actually numeric

Semantics
  [ ] Spend from finance; delivery from platforms
  [ ] Dates align to delivery, not invoice or booking
  [ ] Cost per exposure unit is stable within an order of magnitude
  [ ] Currency and inflation handled consistently on both sides
  [ ] Aggregation rule matches each variable's kind

Coverage
  [ ] Price / promotion present
  [ ] Distribution present (retail/CPG)
  [ ] Competitor activity present if it moves
  [ ] Named events and known breaks flagged
  [ ] Unmapped spend routed to `other`, not dropped

Identifiability
  [ ] >= 104 periods, or a geo panel making up for it
  [ ] Channels vary; nothing is constant
  [ ] Pairwise correlations below ~0.8, VIF below ~10
  [ ] Enough observations per parameter (aim for >= 10)

Reproducibility
  [ ] Pipeline is deterministic and versioned
  [ ] Data fingerprint recorded with the run
  [ ] Taxonomy mapping versioned
```

(Vorm, integriteit, betekenis, dekking, onderscheidbaarheid en herhaalbaarheid: elk vakje moet
kloppen voordat je fit.)

`mmm_ai.data_audit.run_audit(spec)` doet het meeste hiervan automatisch en schrijft
`mmm-workspace/audit/audit_report.md`. Draai het vóór elke fit, en opnieuw bij elke verversing.

---

## Verwante skills

`mmm-datakwaliteit` voor het lezen van de bevindingen uit de audit; `mmm-kanaaltypen` voor wat elke
kolom zou moeten zijn; `mmm-oorzaak-en-gevolg` voor welke variabelen er überhaupt in horen;
`mmm-basislijn-en-trend` voor controls en gebeurtenissen.
