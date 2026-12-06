---
name: mmm-kanaaltypen
description: |
  Hoe elk soort marketingkanaal in een MMM hoort te staan: de rol (paid media, reach-and-frequency, organisch, niet-media-behandeling, control), of het door spend of door blootstelling wordt gestuurd, het gedrag van carryover en saturation, en of er überhaupt een ROAS voor bestaat. Gebruik bij de vraag wat een kolom betekent, het kiezen van adstock en saturation per kanaal, het samenvoegen of splitsen van kanalen, het omgaan met organische, eigen, e-mail-, prijs- of distributievariabelen, de keuze wat in de budgetoptimizer komt, of het onderzoeken van een onaannemelijke uitkomst voor een kanaal.
---

# Betekenis van kanalen: wat elke variabele *is*, en hoe het model hem moet behandelen

De meeste fouten in een MMM die een beoordeling overleven, zijn niet statistisch. Het zijn
categoriefouten: een prijsindex gemodelleerd als mediakanaal, een e-mailprogramma gemeld met een ROAS,
brand search die de eer krijgt voor vraag die TV maakte. Het model kan geen van deze opmerken, omdat
elk ervan een volkomen nette regressie is.

De keuze hieronder ligt vóór elke prior, transformatie en elk rapport.

---

## 1. Vijf rollen, en wat er uit elke rol volgt

| Rol | Adstock | Saturation | Heeft spend | ROAS bestaat | In budgetoptimizer | Teken van de coëfficiënt |
|---|---|---|---|---|---|---|
| **Paid media** | ja | ja | ja | ja | ja | niet negatief |
| **Paid reach & frequency** | ja | ja (op reach) | ja | ja | ja, plus frequentie | niet negatief |
| **Organische media** | ja | ja | **nee** | **nee** | nee | niet negatief |
| **Niet-media-behandeling** | **nee** | **nee** | nee | nee | **nee** | teken volgens de theorie |
| **Control** | nee | nee | nee | nee | nee | vrij |

De rol bepaalt wat het getal *betekent*, en elk framework heeft er expliciete plekken voor: `role` in de
spec van deze repository, `organic_media` / `non_media_treatments` / `controls` in Meridian,
`organic_vars` / `context_vars` in Robyn. In pymc-marketing gaan organische media in `channel_columns`
(ze hebben de transformaties nodig) en niet-media-behandelingen in `control_columns`, met als gevolg dat
je moet onthouden om voor de organische geen ROAS te noemen, want de library rekent er vrolijk een uit.

### Paid media
Geld koopt blootstelling, blootstelling drijft respons, respons vervalt. Dit is de enige rol waarvoor
"ROAS" een goed gestelde vraag is, en de enige die in een budgetoptimizer hoort.

### Paid reach & frequency
Video en TV worden ingekocht als reach × frequentie, en de twee doen verschillende dingen: reach voegt
nieuwe mensen toe, frequentie voegt herhaling toe bij mensen die al bereikt zijn. Frequentie verzadigt
veel sneller dan reach en wordt uiteindelijk negatief door slijtage. Alleen spend modelleren haalt een
CPM-wijziging en een leveringswijziging door elkaar, en maakt vragen over de optimale frequentie
onbeantwoordbaar. Meridian modelleert RF ingebouwd (`reach`, `frequency`, `rf_spend`, en een analyse
`optimal_freq()`); pymc-marketing heeft geen RF-likelihood: zet reach in `channel_columns` en frequentie
in `control_columns`, en zeg in het rapport dat een advies over frequentie buiten de opzet valt.

### Organische media
E-mail, organische social, PR, SEO, eigen content, app-pushberichten. Die hebben carryover en
saturation zoals paid media, dus ze krijgen de transformaties, maar geen kosten, dus **ROAS bestaat
niet**. "E-mail-ROAS = 40" melden is geen indrukwekkende uitkomst, het is delen door een getal dat niet
bestaat. Meld extra eenheden per duizend verzonden mails, of extra eenheden per post.

Ze hebben ook een specifieke valkuil: organische activiteit wordt vaak *veroorzaakt door* betaalde
activiteit. Organisch zoeken stijgt als TV loopt. Organisch zoeken als los kanaal modelleren laat het
model twee keer betalen voor hetzelfde werk: één keer aan TV, één keer aan de organische respons die TV
opleverde. Kies liever een mediator (een funnelmodel) of een control.

### Niet-media-behandeling
Prijs, kortingsdiepte, actievlaggen, distributie/ACV, aantal winkels, voorraad, productlanceringen,
nieuwe verpakkingsgroottes. Ze bewegen de verkoop direct, ze hangen samen met mediaplannen, en ze
hebben geen carryover in de mediazin: een prijsverlaging "vervalt" niet, ze stopt.

Prijs weglaten is de meest voorkomende oorzaak van een te hoge media-ROAS in retail en FMCG. Acties en
media worden samen gepland, dus het effect van de actie gaat naar wat ernaast liep. Heb je precies één
uur om een MMM voor retail te verbeteren, voeg dan prijs toe.

Tekenvoorwaarden tellen hier. Prijs hoort negatief te zijn (of een elasticiteit, in logs); distributie
positief. Robyn heeft `context_signs`; Meridians `non_media_treatments_prior_type="contribution"` zet de
prior op de bijdrage; pymc-marketing heeft een prior nodig met het gewicht aan de juiste kant.

### Control
Weer, macro-indicatoren, spend van concurrenten, categorievolume, kalender. We corrigeren ervoor; we
schrijven er nooit iets aan toe en optimaliseren ze nooit. De taak van een control is voorkomen dat zijn
effect aan media wordt toegeschreven, niet om zelf interessant te zijn.

---

## 2. Spend of blootstelling: wat stuurt de transformatie?

| Invoer van het model | Goed als | Prijs van een fout |
|---|---|---|
| **Spend** | De kosten per eenheid stabiel zijn; geen blootstellingsdata | CPM-inflatie lijkt meer media; een prijsstijging lijkt meer levering |
| **Impressions / GRP's / clicks** | De levering wordt gemeten en de kosten wisselen | Geen, zolang spend ernaast blijft voor de ROAS |
| **Reach** | Video/TV met breed bereik en RF-data | Frequentie-effecten onzichtbaar |

Kies blootstelling, houd spend. Geef in pymc-marketing de blootstelling mee als kanaalkolom en geef
`cost_per_unit` op, zodat ROAS en de optimizer in geld blijven. In Meridian is `media` de blootstelling
en `media_spend` de kosten: die splitsing zit erin.

**Controleer de kosten die eruit volgen.** Deel spend door blootstelling per periode. Echte
veilingprijzen bewegen; ze bewegen geen factor tien tussen het 5e en 95e percentiel. Een wild bereik in
CPM betekent dat spend en levering op verkeerde datums zijn gekoppeld, of op een half gevulde feed: een
datafout die een model trouw omzet in een kanaaleffect.

---

## 3. Gedrag per soort kanaal

Halfwaardetijden gelden voor weekdata; vermenigvuldig met 7 voor dagdata, deel door ~4,3 voor
maanddata. `l_max` hoort ~95% van de impuls te houden: `ceil(log(0.05)/log(alpha))` met
`alpha = 0.5**(1/halflife)`.

| Kanaal | Halfwaardetijd (wk) | Saturation | Adstock | Waar het echt om gaat |
|---|---|---|---|---|
| Brand search | 0,3 | heel snel | geometric | Oogst vraag die anderen maakten. Hoge gemeten ROAS, lage extra ROAS. Alleen een holdout beslecht het. |
| Generieke search | 0,5 | snel | geometric | Vangt bestaande intentie. Veilingprijzen stijgen hard met het aandeel in impressies. |
| Shopping / PMax | 0,4 | snel | geometric | Gedreven door feed en prijs. Neem prijs als control op, anders is de ROAS een prijseffect. |
| Retail media | 0,5 | snel | geometric | Staat naast de aankoop; verstrengeld met de eigen acties van de retailer. |
| Social prospecting | 2,0 | gemiddeld | geometric | Echt extra bereik; langere staart dan retargeting. |
| Social retargeting | 0,4 | snel | geometric | Richt zich op mensen die al betrokken waren. Krijgt in de opbouw te veel eer. |
| Meta (FB+IG) | 1,5 | gemiddeld | geometric | Voeg FB en IG samen, tenzij ze apart worden ingekocht en ingezet. |
| TikTok | 1,5 | gemiddeld | geometric | Creatie slijt snel; verbreed de priors als de spend vlak is. |
| YouTube | 2,5 | traag | geometric | Reach-and-frequency-kanaal; gebruik reach als je die hebt. |
| CTV / OLV | 3,0 | traag | geometric | Carryover zoals TV, targeting zoals digitaal. |
| Lineaire TV | 3,5 | traag | **delayed** | Langste staart, uitgestelde piek. Kies GRP's boven spend. |
| Bioscoop | 3,0 | traag | **delayed** | Lage frequentie, veel aandacht. |
| Display / programmatic | 1,5 | gemiddeld | geometric | Gebruik zichtbare impressies; ruwe impressies bevatten fraude en ongeziene ruimte. |
| Native | 1,0 | gemiddeld | geometric | Gedreven door klikken, lage intentie. |
| Digitale audio / podcast | 2,0 | traag | geometric | Gedeeltelijke aandacht, herhaalde blootstelling. |
| Radio | 2,5 | traag | **delayed** | Hoge frequentie, weinig impact per blootstelling. |
| Buitenreclame (OOH) | 4,0 | traag | **delayed** | Inkoopcycli van twee weken geven trapvormige spend die je makkelijk met seizoen verwart. |
| Print | 3,0 | traag | **delayed** | Verschijningsdatum ≠ leesdatum. |
| Direct mail | 2,0 | gemiddeld | **delayed** | De bezorging loopt dagen tot weken achter op de verzending; de uitgestelde piek is echt. |
| Affiliate | 0,3 | snel | geometric | Betaald op last click. Grotendeels weggekaapt van organisch en brand search. |
| Influencer | 1,5 | gemiddeld | geometric | Grillig en vaak verkeerd gedateerd: gebruik de postdatum, niet de factuurdatum. |
| Sponsoring | 4,0 | traag | **delayed** | Toegerekende spend is vlak en los van blootstelling. Modelleer datums van evenementen of het bereik van uitzendingen. |
| E-mail / CRM | 0,5 | snel | geometric | Organisch: verzendingen, geen spend. Geen ROAS. |
| Organische social | 1,5 | gemiddeld | geometric | Organisch; hangt samen met betaalde levering op hetzelfde platform. |
| Organisch zoeken / SEO | 2,0 | traag | geometric | Verweven met betaald zoeken en merkkracht. Meestal een mediator. |
| Prijs / actie | — | — | **geen** | Niet-media-behandeling, negatief teken (of positief voor kortingsdiepte). |
| Distributie / ACV | — | — | **geen** | Niet-media-behandeling, positief teken. |

Twee patronen liggen onder de hele tabel:

* **Carryover volgt hoe de reclame wordt bekeken.** Een klik converteert nu; een TV-spot wordt
  onthouden. Alles wat voor aandacht wordt ingekocht heeft een lange staart; alles wat voor intentie
  wordt ingekocht niet.
* **Saturation volgt de grootte van het bereikbare publiek.** Brand search verzadigt bijna meteen: er
  zijn maar zoveel mensen die je naam intikken. Landelijke video verzadigt binnen realistische budgetten
  nauwelijks.

---

## 4. Splitsen en samenvoegen

**Splits als de helften zich anders gedragen en anders worden ingezet.**
Brand tegenover generieke search is in de meeste accounts de waardevolste splitsing: ze hebben een
tegengesteld profiel van incrementaliteit, en samengevoegd geven ze een getal dat geen van beide
beschrijft. Prospecting tegenover retargeting is de tweede.

**Voeg samen als de delen altijd samen bewegen.** Hangt de spend van Facebook en Instagram samen met
0,95, dan kan geen model ze scheiden; elke verdeling die het meldt, is de mening van de prior vermomd
als bevinding. Voeg ze samen en meld één eerlijk getal in plaats van twee verzonnen.

De toets is niet organisatorisch maar statistisch: kijk naar de onderlinge correlatie en de VIF. Boven
r ≈ 0,8 of VIF ≈ 10 stel je het model een vraag die de data niet kan beantwoorden.

**Prijs van splitsen**: elk kanaal voegt ~3 parameters toe (verval, steilheid van de saturation,
schaal) zonder nieuwe waarnemingen. Met 104 weken en 10 kanalen zit je op ruwweg 3 waarnemingen per
parameter, en doen de priors het meeste werk. Tel het budget voordat je het elfde kanaal toevoegt.

---

## 5. Kanalen die altijd aan staan

Een kanaal dat nooit uit gaat en nooit van budget verandert, bevat bijna geen informatie. De
coëfficiënt wordt door de prior bepaald, en de saturation-curve bij nul is pure extrapolatie, terwijl
dat precies het gebied is dat een budgetoptimizer verkent als hij overweegt het kanaal te schrappen.

Wat je doet, op volgorde van voorkeur:

1. Draai een holdout-test. Het is de enige manier om de variatie te maken die de historie mist.
2. Gebruik verschillen tussen regio's: hetzelfde kanaal met verschillende intensiteit in verschillende
   markten is variatie, ook als het landelijke totaal vlak is.
3. Verbreed de prior en zeg het in het rapport: dit is een aanname, geen schatting.
4. Weiger een marginale ROAS te noemen onder het waargenomen spendbereik.

Brand search, generieke search die altijd aan staat, en langlopende affiliateprogramma's zijn de
gebruikelijke verdachten.

---

## 6. Plek in de funnel en dubbeltellen

Media hoog in de funnel maken vraag; media laag in de funnel vangen die. Zitten beide in hetzelfde
model, dan krijgt het kanaal onderin de eer voor de vraag die het kanaal bovenin maakte, omdat het in de
tijd dichter bij de conversie zit.

Symptomen: brand search met een onaannemelijk hoge ROAS; TV met een verdacht klein effect; retargeting
die beter presteert dan prospecting.

Drie behandelingen:

* **Mediator- of funnelmodel.** Modelleer zoekvolume of sitebezoek als tussenuitkomst, en modelleer
  daarna conversies gegeven die tussenuitkomst. Het totale effect van een kanaal is het directe effect
  plus het effect via de mediator. pymc-marketing 1.x ondersteunt opbouwen die met de funnel rekening
  houden; dit is ook wat een DAG met `treatment_nodes` / `outcome_node` vastlegt.
* **Control, geen kanaal.** Neem zoekvolume op als control in het conversiemodel, zodat brand search
  alleen de eer krijgt voor wat het toevoegt bovenop de bestaande vraag.
* **Experiment.** Een brand-search-holdout meet het echte getal direct, en is meestal goedkoop omdat
  brand search twee weken in een paar geo's pauzeren weinig kost.

Los dit nooit op door het kanaal onderin te verwijderen. Dan verschuift het effect naar ergens anders in
plaats van naar waar het hoort.

---

## 7. De rol van een kolom bepalen: de vragen

1. **Hebben we een media-eigenaar ervoor betaald?** Nee → organisch of niet-media-behandeling.
2. **Betekent meer ervan meer blootstelling aan reclame?** Nee → niet-media-behandeling of control.
3. **Kunnen we kiezen hoeveel we er volgend kwartaal van inkopen?** Nee → control, en houd het buiten
   de optimizer.
4. **Zou het effect blijven nadat we stopten?** Nee → geen adstock.
5. **Neemt de meeropbrengst af binnen het waargenomen bereik?** Nee → geen saturation, of een bijna
   lineaire.
6. **Wordt het veroorzaakt door de target, of door een ander kanaal?** Ja → het is een mediator of een
   collider, geen kanaal. Zie de skill over oorzakelijk ontwerp.

Vraag 6 vangt de ergste gevallen: websitebezoeken, app-installaties en "leads" zijn meestal gevolgen van
marketing in plaats van invoer ervoor, en ze aan de verklarende kant zetten laat het model verkoop met
verkoop verklaren.

---

## 8. Alarmsignalen in gefitte uitkomsten, en wat ze meestal betekenen

| Uitkomst | Gebruikelijke oorzaak |
|---|---|
| Brand search heeft de hoogste ROAS in het model | Eer van hogerop in de funnel lekt naar beneden |
| Een kanaal heeft een negatieve bijdrage | Spend gedateerd op factuur in plaats van levering; of collineariteit met een variabele met tegengesteld teken |
| Eén kanaal pakt >70% van het media-effect (bij ≥3 kanalen) | Collineariteit: controleer VIF en de correlatiematrix van de spend |
| E-mail of organische social heeft een "ROAS" | Categoriefout: geen spend, geen ROAS |
| Retargeting verslaat prospecting | Selectie-effect, geen media-effect. Valideer met een holdout |
| Een kanaal met lange carryover lijkt zwak | `l_max` te kort, of het optimalisatievenster is smaller dan de carryover |
| Een kanaal dat altijd aan staat heeft een smal, zeker interval | De prior is zeker; de data niet |
| Media verklaren >60% van de verkoop van een gevestigd merk | De baseline wordt uitgehongerd: controleer de intercept en ontbrekende factoren |

---

## Toepassen in de spec

```yaml
channels:
  - column: brand_search_spend
    channel_type: sem_brand
    role: paid_media
    funnel_stage: lower
    always_on: true
    halflife_periods: 0.3
    notes: "Demand harvesting. Holdout scheduled Q2 — treat the modelled ROAS as an upper bound."

  - column: tv_grps
    channel_type: tv
    role: paid_media
    spend_column: tv_spend        # exposure drives the model, spend gives the ROAS
    exposure_column: tv_grps
    funnel_stage: upper
    adstock: delayed
    halflife_periods: 3.5

  - column: email_sends
    channel_type: email
    role: organic_media           # no spend -> the reports will not quote a ROAS

  - column: price_index
    channel_type: price
    role: non_media_treatment     # becomes a control; never adstocked, never optimised
    expected_sign: negative
```

`mmm_ai.utils.channel_classifier.classify_channel()` stelt een soort voor op basis van de kolomnaam;
`get_channel_type()` geeft de halfwaardetijd, plek in de funnel en standaardrol. Het is een startpunt:
kolomnamen liegen, en elke indeling met de klant bevestigen hoort bij de intake.
