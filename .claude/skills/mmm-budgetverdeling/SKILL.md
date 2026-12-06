---
name: mmm-budgetverdeling
description: |
  Budgetverdeling en scenario-analyse vanuit een gefit MMM. Gebruik bij het optimaliseren van spend over kanalen, het zetten van grenzen (bounds) en beperkingen (constraints), het draaien van gevoeligheids- of what-if-scenario's, het vergelijken van de huidige met de optimale verdeling, de keuze tussen een vast budget en een doelrendement, of de vraag of het advies van een optimizer veilig is om op te handelen. Behandelt mmm.budget_optimizer in pymc-marketing 1.x, de optimizer van Meridian en de allocator van Robyn.
---

# Budget optimaliseren

De optimizer is het scherpste instrument in de gereedschapskist en het makkelijkst te misbruiken.
Hij beantwoordt elke vraag die je stelt, ook vragen waarover het model geen informatie heeft, en hij
is het zekerst precies waar hij het minst weet, omdat het geëxtrapoleerde deel van een
saturation-curve glad en braaf verloopt.

Alles hieronder gaat over de vraag zo stellen dat het antwoord bruikbaar is.

---

## 1. Het principe

Een optimale verdeling **maakt het marginale rendement gelijk over de kanalen**, binnen de
beperkingen. Ze rangschikt kanalen niet op gemiddelde ROAS. Op een holle (concave) curve vernietigt
het verschuiven van budget naar een kanaal met een hoge gemiddelde ROAS dat al verzadigd is waarde, en
de gemiddelde ROAS kan je dat niet vertellen.

Twee vragen, twee scenario's:

| Vraag | Scenario |
|---|---|
| "Verdeel onze bestaande € 10 mln opnieuw" | Vast budget: maximaliseer de respons |
| "Hoeveel *zouden* we moeten uitgeven?" | Flexibel budget naar een doelrendement |

De tweede is de waardevollere vraag, en de vraag die de meeste teams nooit stellen. Ligt de
marginale ROAS bij de huidige spend boven 1,0 in meerdere kanalen, dan is het antwoord niet
"herverdelen" maar "meer uitgeven".

---

## 2. pymc-marketing 1.x

```python
opt = mmm.budget_optimizer("2026-01-05", "2026-03-30")

result = opt.allocate_budget(
    total_budget=1_000_000,
    budget_bounds={
        "tv_grps":      (150_000, 400_000),
        "sem_spend":    ( 80_000, 250_000),
        "social_spend": ( 50_000, 300_000),
    },
)   # -> BudgetOptimizationResult   (a tuple in earlier versions; changed in 1.1)
```

`mmm.budget_optimizer(start, end)` is de aanbevolen ingang: hij bouwt het optimalisatiemodel,
berekent `num_periods` en haalt `adstock_periods` uit de gefitte adstock, zodat het effect dat
binnenkomt en doorloopt (carry-in en carry-over) goed gaat. Maak je `BudgetOptimizer` zelf aan, dan
moet je dat zelf goed doen.

**Het venster moet minstens zo lang zijn als de carryover.** Optimaliseer je een venster van 13 weken
voor een kanaal met een effectieve carryover van 16 weken, dan telt alleen de respons die binnen het
venster valt. Daardoor krijgen media met een lange carryover stelselmatig te weinig budget.
`mmm.effective_carryover_lags()` geeft `l_max` plus de extra carryover van geregistreerde effecten.

Voor kanalen die niet in geld zijn gemeten (impressions, GRP's) geef je `cost_per_unit` mee, zodat de
optimizer in geld rekent. Eigen doelfuncties gaan via `utility_function` en `set_constraints`.

```python
mmm.plot.budget_allocation()
mmm.plot.allocated_contribution_by_channel_over_time()
```

## Meridian

```python
from meridian.analysis import optimizer
opt = optimizer.BudgetOptimizer(mmm)

fixed = opt.optimize(fixed_budget=True, budget=1_000_000,
                     spend_constraint_lower=0.3, spend_constraint_upper=0.3,
                     use_optimal_frequency=True)

flexible = opt.optimize(fixed_budget=False, target_roi=1.5)

fixed.output_optimization_summary("optimization.html", ".")
```

De beperkingen van Meridian zijn relatief (standaard ±30% van de huidige spend), een verstandige
standaard voor een plan dat mensen moeten uitvoeren. `use_optimal_frequency=True` optimaliseert ook
de frequentie voor RF-kanalen (reach and frequency), een knop die geen ander framework biedt.

## Robyn

```r
AllocatorCollect <- robyn_allocator(
  InputCollect = InputCollect, OutputCollect = OutputCollect,
  select_model = select_model,
  scenario = "max_response",        # or "target_efficiency"
  total_budget = 1000000, date_range = "last_12",
  channel_constr_low = 0.7, channel_constr_up = 1.5,
  constr_mode = "eq"                # "ineq" allows underspending
)
```

De allocator van Robyn is snel en zijn grafieken zijn van de drie het best voor een
marketingpubliek. `constr_mode = "ineq"` is het gebruiken waard als het eerlijke antwoord "minder
uitgeven" zou kunnen zijn.

---

## 3. De grenzen zijn de belangrijkste invoer

Een optimizer zonder grenzen adviseert nul voor sommige kanalen en een vertienvoudiging voor andere,
omdat niets in de wiskunde dat tegenhoudt. Grenzen leggen vast wat uitvoerbaar is en waar het model
bewijs heeft.

**Zet grenzen vanuit drie overwegingen, en neem de strengste:**

1. **Bewijs.** Laat de optimizer niet meer dan ~50% buiten het waargenomen spendbereik gaan.
   Daarbuiten is de curve de vorm van de prior, geen bevinding.
2. **Uitvoerbaarheid.** Media kunnen niet van de ene op de andere dag verdrievoudigen. Ruimte is
   beperkt, er zijn contracten, teams hebben beperkte capaciteit. TV-upfronts liggen maanden vooruit
   vast; buitenreclame (OOH) wordt in vaste cycli ingekocht.
3. **Risico.** Een kanaal naar nul brengen kost de mogelijkheid om erover te leren, en vaak ook
   tarieven en partnerschappen die duur zijn om opnieuw op te bouwen.

Een praktische standaard is ±30% van de huidige spend, ruimer voor kanalen met sterk bewijs en
krapper voor kanalen met brede intervallen.

**Sta nul nooit toe, tenzij nul echt een optie is.** De saturation-curve vlak bij nul is bijna altijd
extrapolatie, zeker bij kanalen die altijd aan staan, en een advies om een kanaal uit te zetten is
het advies dat het vaakst onomkeerbaar wordt uitgevoerd.

---

## 4. Beperkingen naast de grenzen

Echte plannen hebben structuur die de optimizer moet weten:

* **Minimale zinvolle spend.** Onder een drempel koopt een kanaal geen betekenisvol bereik.
* **Vastgelegde spend.** Upfronts, sponsoring, gecontracteerde buitenreclame.
* **Portefeuilleregels.** "Minstens 40% bovenin de funnel", "merk mag niet onder x".
* **Groepsbudgetten.** Totaal digitaal, totaal offline.
* **Frequentiegrenzen.** Alleen Meridian.

pymc-marketing: `opt.set_constraints([...])`. Meridian: spendbeperkingen per kanaal.
Robyn: `channel_constr_low` / `channel_constr_up` per kanaal.

---

## 5. Optimaliseren met onzekerheid

De optimizer werkt meestal op het gemiddelde van de posterior, en gooit daarmee precies de informatie
weg die je voorzichtig zou moeten maken. Twee manieren om die terug te brengen:

**Optimaliseer per draw.** Draai de verdeling voor een steekproef van posterior-draws en kijk naar de
spreiding van de geadviseerde verdelingen. Een kanaal waarvan het geadviseerde budget tussen de draws
van € 50k tot € 400k loopt, is niet goed genoeg gemeten om te optimaliseren.

**Beoordeel het advies onder onzekerheid.** Neem de optimale verdeling en bereken de posterior van de
respons ervan. Vergelijk die met die van de huidige verdeling. Overlappen de intervallen sterk, dan is
de kop "12% meer opbrengst" niet te onderscheiden van ruis, en is het eerlijke advies een kleinere
stap plus een test.

Geen van beide zit in de frameworks ingebouwd. Beide zijn de moeite waard vóór een plan dat echt geld
verschuift.

---

## 6. Gevoeligheid en scenario's

```python
mmm.sensitivity.run_sweep(
    "channel_data", sweep_values=np.linspace(0.5, 1.5, 11),
    var_names="channel_contribution", sweep_type="multiplicative",
)
mmm.plot.sensitivity_analysis()
```

Scenario's die hun plek in een terugkoppeling verdienen:

* **Huidig plan**: de basis waarmee alles wordt vergeleken.
* **Optimaal, onbeperkt binnen het bewijs**: het plafond.
* **Optimaal, beperkt tot uitvoerbare stappen**: het realistische advies.
* **±20% totaalbudget**: beantwoordt "wat als finance ons kort?" voordat het wordt gevraagd.
* **Kanaal uit**: voor elk kanaal dat onder vuur ligt.
* **Marginale ROAS per kanaal bij het plan**: laat zien *waarom* het advies is wat het is.

Het laatste is het overtuigendste stuk in een budgetgesprek: een grafiek van het marginale rendement
bij de huidige spend verklaart het hele advies, zonder dat iemand de optimizer hoeft te vertrouwen.

---

## 7. Voordat je op het advies van een optimizer handelt

- [ ] Het model is door zijn diagnose gekomen: convergence, baseline, CV-gat.
- [ ] De baseline is aannemelijk en nooit negatief.
- [ ] De grenzen houden elk kanaal binnen, of vlak bij, zijn waargenomen spendbereik.
- [ ] Het optimalisatievenster is minstens zo lang als de effectieve carryover.
- [ ] Het advies is gecontroleerd onder de onzekerheid van de posterior, niet alleen bij het
      gemiddelde.
- [ ] Kanalen met brede intervallen krijgen geen grote verschuivingen.
- [ ] Het advies is uitvoerbaar: ruimte, contracten, doorlooptijden.
- [ ] Iemand die de mediamarkt kent, heeft het nagekeken.
- [ ] Het plan gaat in stappen, met een meetmoment vóór de volgende stap.

**Doe de verandering in stappen.** 30% van een budget verschuiven op gezag van een model is een
gok op een model. 10% verschuiven, meten en dan weer verschuiven is een meetprogramma, en de eerste
stap levert precies de variatie in spend op die het volgende model nodig heeft.

---

## 8. Wat er misgaat

| Symptoom | Oorzaak |
|---|---|
| Adviseert nul voor een kanaal | Optimizer zonder grenzen extrapoleert onder de waargenomen spend |
| Adviseert een vertienvoudiging | Hetzelfde, de andere kant op; de curve is daar vlak en het model weet dat niet |
| Kanalen met lange carryover krijgen te weinig | Venster korter dan `effective_carryover_lags()` |
| Extra opbrengst lijkt onaannemelijk groot | Extrapolatie, of een verzadigd kanaal dat lineair is gemodelleerd |
| Verdeling slingert tussen verversingen | Het onderliggende model is niet identificeerbaar |
| Optimizer komt niet tot een oplossing | Onmogelijke beperkingen, of grenzen die het totaalbudget niet toelaten |
| Advies spreekt het mediateam tegen | Soms is dat de bevinding; vaker een beperking die zij kennen en het model niet |

---

## 9. De uitkomst presenteren

Drie dingen, in deze volgorde:

1. **De grafiek van het marginale rendement.** Waarom het advies er is.
2. **De verschuiving.** Huidig tegenover geadviseerd per kanaal, in geld, met de beperking die elk
   kanaal begrensde.
3. **De verwachte winst, met zijn interval**, en wat die zou weerleggen.

En één zin die het gesprek eerlijk houdt:

> *Dit is de beste verdeling met wat het model kan zien. De kanalen met de breedste marges zijn de
> kanalen die we nooit hebben getest; een geo-holdout op [kanaal] zou de grootste bron van
> onzekerheid in dit plan kleiner maken.*

---

## Verwante skills

`mmm-bijdrage-en-rendement` voor marginaal tegenover gemiddeld rendement; `mmm-validatie` voor de
vraag of het model goed genoeg is om op te optimaliseren; `mmm-testen-en-kalibreren` om de cirkel
rond te maken; `mmm-pymc-marketing-naslag` §9 voor de exacte signaturen.
