---
name: mmm-bijdrage-en-rendement
description: |
  Een gefit MMM goed omzetten naar bijdragen per kanaal, ROAS, CPA, marginaal rendement en responscurves. Gebruik bij het ophalen van bijdragen, het berekenen van rendementsmaten met hun onzekerheid, het lezen van saturation-curves, het opdelen (decompositie) van de target, het vergelijken van efficiëntie tussen kanalen, of het onderzoeken van een onaannemelijke toewijzing. Behandelt de tegenfeitelijke (counterfactual) incrementaliteit van pymc-marketing 1.x en het verschil tussen gemiddeld en marginaal rendement.
---

# Toewijzing en interpretatie

Bij de toewijzing (attribution) wordt een gefit model een beslissing, en daar ontstaan de meeste
fouten die in een directiekamer belanden. Vier ervan veroorzaken bijna alle schade:

1. Ruwe bijdragen delen door spend in plaats van een tegenfeitelijke berekening te maken.
2. Vergeten dat bijdragen in de posterior genormaliseerd zijn.
3. Gemiddelde ROAS melden terwijl de beslissing marginale ROAS nodig heeft.
4. Puntschattingen melden voor grootheden waarvan het interval de beslissing overspant.

---

## 1. Tegenfeitelijke incrementaliteit: de goede manier

```python
incr = mmm.incrementality

roas  = incr.contribution_over_spend(frequency="quarterly")
cpa   = incr.spend_over_contribution(frequency="monthly")
mroas = incr.marginal_contribution_over_spend(frequency="quarterly")
inc   = incr.compute_incremental_contribution(frequency="monthly", include_carryover=True)
```

Elk geeft een xarray-object met de volledige posterior, dims `(chain, draw, date, channel)`, dus je
krijgt intervallen, geen punt.

Het werkt door het model opnieuw te draaien met aangepaste spend en het verschil te nemen. Dat telt om
drie redenen:

* **Het houdt rekening met de link-functie.** Bij een log-link combineren onderdelen
  vermenigvuldigend, en `contribution / spend` is dan gewoon de verkeerde rekensom.
* **Het telt carryover mee die buiten het venster valt.** TV-spend van een kwartaal werkt het
  volgende kwartaal nog door; `include_carryover=True` telt dat mee.
* **Het beantwoordt de vraag die echt wordt gesteld**, "wat was er gebeurd zonder deze spend", in
  plaats van "welk getal heeft het model aan deze term gegeven".

Gebruik `start_date` / `end_date` om een periode af te bakenen, en `num_samples` om precisie te ruilen
voor snelheid.

## 2. Directe bijdragen, als je die nodig hebt

```python
scale = float(mmm.get_scales_as_xarray()["target_scale"])
contrib = mmm.idata["posterior"]["channel_contribution"] * scale   # identity link only

df  = mmm.compute_mean_contributions_over_time(central_tendency="median")
ds  = mmm.compute_counterfactual_contributions_dataset()           # link-aware, any link
```

**`channel_contribution` in de posterior is genormaliseerd.** Vermenigvuldig met `target_scale`
voordat je het met iets echts vergelijkt. Een bijdrage van 0,13 is geen 13% en geen € 0,13: het is
0,13 in eenheden geschaald op het maximum.

**`intercept_contribution` heeft geen `date`-dimensie** als de intercept constant is. Hij geldt in
elke periode, dus je moet hem over de datums uitspreiden voordat je optelt. Vergeet je dat, dan schat
je de baseline een factor *aantal periodes* te laag, en precies zo "laat" een model zien dat media
90% van de verkoop maken.

```python
from mmm_ai.diagnostics import decompose
dec = decompose(mmm.idata)      # handles scaling and broadcasting
print(dec["shares"])            # intercept / trend / seasonality / controls / media
```

Gebruik bij een **log-link** geen `add_original_scale_contribution_variable` op een onderdeel: dat
geeft `exp(component) * target_scale`, een vermenigvuldigingsfactor in plaats van een optelbare
bijdrage. Gebruik `compute_counterfactual_contributions_dataset()`.

## 3. Samenvattingen

`mmm.summary` is een kant-en-klare `MMMSummaryFactory`:

```python
mmm.summary.contributions()      mmm.summary.roas()
mmm.summary.channel_share_hdi()  mmm.summary.total_contribution()
mmm.summary.channel_spend()      mmm.summary.waterfall()
mmm.summary.saturation_curves()  mmm.summary.change_over_time()
mmm.table()
```

---

## 4. Gemiddeld en marginaal rendement: niet dezelfde vraag

| Maat | Vraag | Gebruik voor |
|---|---|---|
| **Gemiddelde ROAS** | Wat heeft dit kanaal in totaal opgeleverd? | Rapporteren, verantwoording achteraf |
| **Marginale ROAS** | Wat zou de *volgende* euro opleveren? | **Budgetbeslissingen** |

Op elke holle saturation-curve ligt de marginale ROAS onder de gemiddelde, en het verschil wordt
groter naarmate het kanaal meer verzadigd is. Een kanaal met een gemiddelde ROAS van 4,0 en een
marginale ROAS van 0,9 is een succes uit het verleden en een vergissing nu: meer geld erin vernietigt
waarde.

**Budget herverdelen is een marginale vraag.** Een optimale verdeling maakt het marginale rendement
gelijk over de kanalen, niet het gemiddelde. Kanalen rangschikken op gemiddelde ROAS en budget naar
de top van die lijst schuiven, geeft verzadigde kanalen stelselmatig te veel.

```python
mroas = mmm.incrementality.marginal_contribution_over_spend(frequency="quarterly")
```

Voor targets die geen geld zijn, geldt hetzelfde onderscheid voor CPA: gemiddelde CPA tegenover de
kosten van de volgende aanwinst.

---

## 5. Onzekerheid is het eindproduct

```python
import arviz as az
roas = mmm.incrementality.contribution_over_spend(frequency="quarterly")
mean = roas.mean(dim=("chain", "draw"))
ci   = az.hdi(roas, hdi_prob=0.89)

# The question a decision-maker is actually asking:
p_above_1 = float((roas > 1.0).mean())
```

`P(ROAS > 1)` en `P(ROAS van kanaal A > die van kanaal B)` zijn nuttiger dan een puntschatting, omdat
ze de beslissing direct beantwoorden. "De ROAS van TV is 2,1" lokt tegenspraak uit; "er is 85% kans
dat TV meer oplevert dan het kost, en 60% kans dat het display verslaat" lokt een beslissing uit.

Een kanaal waarvan het 89%-interval van 0,5 tot 5,0 loopt, is niet gemeten. Zeg dat, en stel het
experiment voor dat het smaller zou maken, in plaats van het middelpunt te noemen.

---

## 6. Responscurves

```python
curve = mmm.sample_saturation_curve(
    max_value=1.0,          # SCALED space: original_max / channel_scale.mean()
    num_points=100, num_samples=500, original_scale=True,
)
mmm.plot.saturation_curves(curve=curve)
mmm.plot.saturation_curves_scatter()   # with the observed spend points overlaid
mmm.plot.marginal_curve()
```

Lees drie dingen:

* **Waar de huidige spend zit.** Op het steile deel betekent ruimte; op het vlakke deel betekent
  verzadiging.
* **Hoe breed de band op dat punt is.** Een brede band bij de huidige spend betekent dat de curve
  niet bepaald is waar het ertoe doet.
* **Waar de waargenomen data ophoudt.** Alles voorbij het meest rechtse punt is extrapolatie uit de
  vorm van de prior, geen bewijs.

De grafiek met de punten erover is de nuttigste van de drie, juist omdat hij het laatste punt laat
zien. Een advies om de spend te verdubbelen op een kanaal waarvan de data bij het huidige niveau
ophoudt, is een advies over je prior.

---

## 7. Decompositie

```python
mmm.plot.waterfall_components_decomposition()
mmm.plot.contributions_over_time()
mmm.plot.channel_contribution_share_hdi()
```

Bij een identity-link tellen de onderdelen precies op tot de gefitte target. Bij een log-link niet,
om de reden in §2.

**Lees de baseline vóór welk kanaalgetal dan ook.** Is die negatief, onder ~30% of boven ~95% van de
target, dan komen de kanaalgetallen uit een kapotte decompositie en is geen ervan bruikbaar. Zie
`mmm-basislijn-en-trend`.

---

## 8. Efficiëntie in beeld

Voor elk kanaal vier getallen samen:

| Getal | Betekenis |
|---|---|
| Aandeel in de bijdrage | % van het media-effect |
| Aandeel in de spend | % van het budget |
| Efficiëntieverhouding | aandeel bijdrage ÷ aandeel spend; > 1 presteert beter dan zijn budget |
| Marginale ROAS | wat de volgende euro oplevert |

| Patroon | Lees als | Actie |
|---|---|---|
| Hoge mROAS, laag spendaandeel, steile curve | Te weinig geïnvesteerd | Verhogen, in stappen die je kunt meten |
| Lage mROAS, hoog spendaandeel, vlakke curve | Verzadigd | Verlagen en elders inzetten |
| Hoge gemiddelde ROAS, lage mROAS | Succes uit het verleden, nu verzadigd | Vasthouden; niet opschalen |
| Breed interval, welk gemiddelde ook | Niet gemeten | Eerst testen, dan handelen |

De laatste rij wordt het vaakst genegeerd. Een kanaal met een breed interval hoort een experiment op
te leveren, geen budgetverschuiving in welke richting dan ook.

---

## 9. Eenheden van de target

Voor targets die geen geld zijn, bestaat ROAS niet zonder een waarde per eenheid.

| Target | Belangrijkste maat | Daarnaast |
|---|---|---|
| Omzet | ROAS | Extra omzet |
| Conversies / aanmeldingen | **CPA** (kosten per extra aanwinst) | ROAS als `value_per_unit` bekend is |
| Volume | Kosten per extra eenheid | Hetzelfde |

```python
cpa = mmm.incrementality.spend_over_contribution(frequency="quarterly")
```

Is er een waarde per eenheid, meld dan beide en zeg welke de aanname is. Meridian noemt dit CPIK
(cost per incremental KPI). Zie `mmm-doeleenheden`.

**Organische en eigen kanalen hebben geen spend, dus geen ROAS.** "E-mail-ROAS = 40" melden is delen
door een getal dat niet bestaat. Meld extra eenheden per duizend verzonden mails.

---

## 10. Een onaannemelijke uitkomst onderzoeken

| Uitkomst | Gebruikelijke oorzaak | Controleer |
|---|---|---|
| Brand search heeft de hoogste ROAS | Oogst vraag die media hogerop maakten | Funnelstructuur; draai een brand-search-holdout |
| Een kanaal is negatief | Spend gedateerd op factuur in plaats van levering, of collineariteit | Eerst de datums, dan de correlatiematrix |
| Eén kanaal pakt >70% (bij ≥3 kanalen) | Collineariteit | VIF, onderlinge correlatie |
| Media verklaren >60% van de target | Uitgehongerde baseline, meestal door ontbrekende prijs of distributie | `decompose()`, dan de set controls |
| Bijdragen tellen niet op tot de target | Genormaliseerde schaal, niet uitgespreide intercept, of een log-link | `decompose()` regelt alle drie |
| ROAS zit er ordes van grootte naast | Bijdragen niet teruggeschaald met `target_scale` | Vergelijk met de totale waargenomen target |
| Alles ziet er uitstekend uit | Seizoen of trend zonder control die met alles samenhangt | Aandeel van de baseline |
| Retargeting verslaat prospecting | Selectie, geen effect | Holdout-test |

---

## 11. De toewijzing uitleggen

**Zeg wat voor getal het is.** De ROAS uit een MMM is *incrementeel*: wat anders niet was gebeurd. Hij
is niet te vergelijken met de last-click-ROAS van een platform, die de conversies telt die het
platform ziet en gebruikers claimt die het heeft getarget. Bij kanalen onderin de funnel verschillen
die twee een paar keer, en ze zonder dat voorbehoud naast elkaar zetten begint een discussie die
niemand wint.

**Begin met de marge.** "TV levert tussen € 1,60 en € 2,40 per euro op, waarschijnlijk € 2,00"
overleeft kritiek. "De ROAS van TV is 2,0" nodigt iemand uit een week te vinden waarin dat niet zo
was.

**Scheid gemeten van afgeleid.** Kanalen die met een experiment zijn gekalibreerd, verdienen in het
deck meer vertrouwen dan kanalen die het model uit historische variatie heeft afgeleid. Zeg welke
welke is.

**Vergelijk niet tussen modellen.** De ROAS uit een omzetmodel en de ROAS uit een model op
zoekvolume meten verschillende uitkomsten en staan niet op dezelfde schaal.

---

## Verwante skills

`mmm-basislijn-en-trend`: lees eerst de baseline.
`mmm-budgetverdeling`: marginale rendementen omzetten naar een verdeling.
`mmm-oorzaak-en-gevolg`: waarom een coëfficiënt misschien geen oorzakelijk effect is.
`mmm-rapporteren`: inkadering per doelgroep.
`mmm-pymc-marketing-naslag` §7: exacte signaturen.
