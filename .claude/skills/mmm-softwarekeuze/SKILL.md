---
name: mmm-softwarekeuze
description: |
  Kiezen tussen pymc-marketing, Google Meridian, Meta Robyn en andere MMM-frameworks, en overstappen van het ene naar het andere. Gebruik bij de start van een project en de keuze in welk framework je bouwt, als een klant al een model in een ander framework heeft, bij het naast elkaar leggen van uitkomsten uit verschillende frameworks, bij de vraag "moeten we Meridian of Robyn gebruiken", of als iets uit de spec niet in het gekozen framework kan.
---

# Een MMM-framework kiezen

Het framework doet er minder toe dan de data, de oorzakelijke opzet en of je een experiment hebt: die
bepalen of het antwoord klopt. Het framework bepaalt wat je *kunt uitdrukken*, hoe onzekerheid wordt
gemeld, en hoeveel werk een vraag kost.

Versies gecontroleerd in augustus 2026: **pymc-marketing 1.1.0**, **google-meridian 1.8.0**,
**Robyn 3.12.1**. (Deze repository gebruikt pymc-marketing 1.5.0; zie `requirements-lock.txt`.)
LightweightMMM is gearchiveerd en hoort niet in nieuw werk.

---

## 1. De keuze, op volgorde

```
Do you have a geo panel with population data?
  └─ yes, and reach/frequency matters ......................... Meridian
  └─ yes, and you need custom structure or a log link ......... pymc-marketing
  └─ yes, otherwise .......................................... Meridian or pymc-marketing

National only?
  └─ R team, need fast exploration + a strong allocator ....... Robyn
  └─ need real uncertainty, custom priors, mediation .......... pymc-marketing
  └─ want ROI priors and a guided workflow ................... Meridian (national mode)

Non-negotiable requirements that force the choice:
  Reach & frequency optimisation ............................. Meridian (only option)
  Multiplicative / log-link model ............................ pymc-marketing (only option)
  DAG-based causal identification ............................ pymc-marketing (only option)
  Funnel / mediation structure ............................... pymc-marketing (only option)
  Arbitrary custom priors or likelihood ...................... pymc-marketing
  Hierarchical geo pooling ................................... Meridian or pymc-marketing
  Must run in R .............................................. Robyn
```

In het kort: een geo-panel met bevolkingsdata wijst naar Meridian of pymc-marketing; alleen landelijk
met een R-team wijst naar Robyn. Reach & frequency kan alleen Meridian; een log-link, een DAG of een
funnelstructuur alleen pymc-marketing.

---

## 2. Vergelijking

| | **pymc-marketing 1.1** | **Meridian 1.8** | **Robyn 3.12** |
|---|---|---|---|
| Taal / backend | Python / PyMC | Python / TF Probability | R / glmnet + Nevergrad |
| Aanpak | Bayesiaans | Bayesiaans | Frequentistisch (ridge) |
| Geo-hiërarchie | `dims=("geo",)` | ingebouwd, gewogen naar bevolking | **geen** |
| Media-prior | coëfficiënt | **ROI / mROI / bijdrage / coëfficiënt** | grenzen + tekens |
| Onzekerheid | posterior | posterior | spreiding op het Pareto-front + bootstrap-intervallen |
| Adstock | geometric, delayed, Weibull CDF/PDF, binomial, geen | geometric, binomial | geometric, Weibull CDF/PDF |
| Adstock per kanaal | ja (`MediaConfigList`) | ja (map `adstock_decay_spec`) | **nee** |
| Saturation | 9 vormen | Hill of geen | alleen Hill |
| Tijdseffecten | Fourier, LinearTrend, HSGP | knots (+ automatische keuze) | Prophet |
| Link-functie | identity of **log** | identity | identity |
| Reach & frequency | nee | **ingebouwd + optimale frequentie** | nee |
| Organische media | via een strikte rolindeling | **eigen plek** | `organic_vars` |
| Niet-media-behandelingen | via `control_columns` | **eigen plek** | `context_vars` + tekens |
| Kalibratie met experimenten | **term in de likelihood** (`add_lift_test_measurements`) | ROI-prior + kalibratieperiode | derde doelfunctie |
| DAG / oorzakelijke identificatie | **ja** (dowhy) | nee | nee |
| Mediatie / funnel | **ja** | nee | nee |
| Ingebouwde datacontrole | de audit draai je zelf | **EDA-vangrail blokkeert slechte fits** | invoercontroles |
| Budgetoptimizer | `mmm.budget_optimizer()` | `BudgetOptimizer` + scenario's | `robyn_allocator` (uitstekend) |
| Cross-validation | `TimeSliceCrossValidator` | `holdout_id` | `ts_validation` |
| Snelheid | gemiddeld | gemiddeld (GPU helpt) | **snel** |
| Rapportages | set grafieken + samenvattingen | **HTML-samenvatting + optimalisatierapporten** | one-pagers + grafieken van de allocator |
| Leercurve | steil (een gereedschapskist) | gemiddeld (een applicatie) | gemiddeld |

---

## 3. Waar elk echt het best in is

**pymc-marketing: de gereedschapskist voor modelleren.**
Kies het als het model iets moet zeggen wat de andere niet kunnen uitdrukken: een multiplicatieve
opbouw, een funnel waarin TV via brand search werkt, een set correcties uit een DAG, een eigen
likelihood, een R2D2-prior die de verdeling van variantie tussen baseline en media direct vastlegt, of
een lift test die als harde voorwaarde in de likelihood komt in plaats van als voorkeur. Het is ook de
enige waarbij "voeg een onderdeel toe" gewoon een middag werk is.

De keerzijde: het laat je zonder klagen een slecht model bouwen. Er is geen vangrail; de discipline
ligt bij jou.

**Meridian: de goed ontworpen applicatie.**
Kies het als je een geo-panel hebt en standaard de structureel juiste aanpak wilt: weging naar
bevolking, ROI-priors die kalibratie met een experiment tot één regel maken, aparte plekken voor
organische en niet-mediavariabelen, ingebouwde reach & frequency, en een EDA-vangrail die weigert data
met ernstige problemen te fitten. De HTML-samenvatting en de optimalisatierapporten zijn van de drie
de beste stukken voor stakeholders zonder extra werk.

De keerzijde is starheid. Geen log-link, geen Fourier-seizoen, geen mediatie, vaste families van
parameters, en een zware afhankelijkheid van TensorFlow.

**Robyn: de snelle verkenner.**
Kies het voor landelijke modellen in een R-team, als je snel veel opzetten wilt doorlopen en de
uitvoer van de allocator het eindproduct is. De refresh-werkwijze houdt kwartaalupdates stabiel, en
het opslaan van modellen als JSON maakt uitkomsten echt herhaalbaar.

De keerzijde: geen geo-hiërarchie, geen posterior, en een ingebouwde voorkeur (DECOMP.RSSD) die het
effectaandeel van elk kanaal naar zijn aandeel in de spend duwt.

**Gebruik LightweightMMM niet.** Gearchiveerd. Meridian is de opvolger van Google.

---

## 4. Twee frameworks naast elkaar

De moeite waard als de beslissing groot is en de frameworks het oneens zijn op een manier waar je van
leert. Niet de moeite waard als gewoonte.

**Eerlijk vergelijken:** vergelijk *beslissingen*, geen puntschattingen. "Beide zeggen: verschuif
budget van affiliate naar prospecting" is een stevige bevinding. "De een zegt TV-ROAS 2,1 en de ander
2,6" is ruis uit verschillende aannames over de opbouw, en het gemiddelde geeft een getal dat geen
van beide modellen steunt.

**Verwacht verschillen door bekende oorzaken:**

| Bron | Effect |
|---|---|
| Flexibiliteit van de baseline (knots, Fourier of HSGP) | Vaak de grootste oorzaak van het verschil in media-aandeel |
| Soort saturation (Hill of logistic) | Verandert de marginale ROAS meer dan de gemiddelde ROAS |
| Soort adstock | Verschuift de timing van de eer tussen kanalen |
| Vorm van de prior (ROI of coëfficiënt) | Andere ingebakken verwachtingen, ook als beide "niet-informatief" aanvoelen |
| Geo-pooling of landelijk optellen | Pooling maakt intervallen meestal smaller en kan het punt verschuiven |
| DECOMP.RSSD (alleen Robyn) | Trekt effectaandelen naar spendaandelen |

Zijn de frameworks het oneens over een beslissing, dan is dat de bevinding: de data wijst het antwoord
niet aan, en de volgende stap is een experiment, geen derde model.

---

## 5. Overstappen

`mmm_ai` houdt de spec los van het framework, zodat een project opnieuw kan worden omgezet in plaats
van opnieuw gebouwd:

```python
from mmm_ai.model_factory import compile_spec
spec.framework = "meridian"
result = compile_spec(spec, priors=priors, build=False)
print(result.code)          # runnable Meridian script
print(result.unsupported)   # what Meridian cannot express from this spec
print(result.data_contract) # the shape it needs
```

`result.unsupported` is het belangrijke veld. Een onderdeel van de spec dat stil verdwijnt, is hoe
een model iets anders gaat betekenen dan de maker denkt.

### Aandachtspunten bij overstappen

**pymc-marketing → Meridian.** Fourier-seizoen heeft geen tegenhanger: kies een aantal knots. Een
delayed adstock wordt `binomial` met een andere vorm. Een log-link kan niet mee. Coëfficiënt-priors
moeten als ROI-priors worden uitgedrukt. Winst: geo-hiërarchie, RF, aparte plekken voor organisch en
niet-media.

**Meridian → pymc-marketing.** ROI-priors moeten naar coëfficiënt-priors worden omgezet, of vervangen
door voorwaarden uit lift tests (meestal beter). Knots worden `LinearTrend` of
`time_varying_intercept`; kies een lengthscale die grover is dan het flightingpatroon van je media.
RF-kanalen verliezen de frequentie: modelleer reach, en zeg dat frequentie buiten de opzet valt.

**Robyn → Bayesiaans.** Grenzen van hyperparameters worden priors: centreer op het midden van de
grens, kies sigma uit de breedte, en meld dat dit informatie verzint die in de grenzen niet zat.
`context_signs` worden de toegestane bereiken van priors. Prophet-termen worden Fourier-termen plus
expliciete vlaggen voor feestdagen. De spreiding op het Pareto-front wordt geen posterior: probeer het
niet.

**Alles → Robyn.** Priors worden grenzen. De geo-structuur gaat verloren. Adstock per kanaal gaat
verloren. Verwacht dat de doelfunctie DECOMP.RSSD de uitkomsten richting de spendaandelen duwt.

---

## 6. Veelgestelde vragen

**"Meridian is van Google, dus is het beter?"**
Het is beter *in waarvoor het is ontworpen*: geo-hiërarchische modellen met ROI-priors en RF. Het is
geen algemene gereedschapskist voor Bayesiaans modelleren en probeert dat ook niet te zijn.

**"Robyn is gratis en snel, waarom niet gewoon dat?"**
Voor een landelijk model met lift tests en een verdeelvraag is het een redelijke keuze. Het kan geen
geo-hiërarchie en geeft geen posterior; telt een van die twee, dan is het het verkeerde gereedschap.

**"Kunnen we de frameworks niet gewoon middelen?"**
Nee. Ze hebben andere aannames over de opbouw ingebakken, dus het gemiddelde is een model dat niemand
heeft opgezet. Vergelijk beslissingen, meld de bandbreedte, en los het verschil op met een experiment.

**"De klant heeft al een Robyn-model."**
Dan is het een brownfield-project. Haal de effectaandelen en hyperparameters eruit als *priors* voor
het nieuwe model, houd dezelfde kanaalindeling zodat uitkomsten vergelijkbaar zijn, en reken erop dat
je moet uitleggen waarom de getallen bewogen. Zie `mmm-nieuw-of-bestaand`.

**"Welke is het best voor een eerste MMM?"**
Meridian als je geo-data hebt: de vangrails en standaarden voorkomen de meest gemaakte fouten.
pymc-marketing als je een sterke achtergrond in modelleren hebt en flexibiliteit nodig hebt. Hoe dan
ook: besteed de eerste week aan de data en de oorzakelijke opzet, niet aan het framework.
