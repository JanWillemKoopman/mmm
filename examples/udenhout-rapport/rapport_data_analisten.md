# Media mix model Van den Udenhout – verantwoording voor data-analisten

**Fictieve proefdata** · 6 december 2026 · eindmodel `2026-12-06_udenhout_final_B`
pymc-marketing 1.5.0 · PyMC 6.4.0 · ArviZ 1.3.0 · Python 3.12 · random seed 42

Dit rapport legt uit hoe het model is gebouwd, welke keuzes daarbij zijn gemaakt en hoe betrouwbaar de uitkomst is. De begrippen staan uitgelegd in `docs/begrippen.md`. Het advies zelf staat in `rapport_cmo.md`.

---

## Conclusie vooraf

- **Het model is goed genoeg om een voorzichtige budgetverschuiving (±25% per kanaal) op te baseren.** Voor grotere stappen is het nog niet goed genoeg.
- **Het rekenwerk is in orde, en het model voorspelt weken die het niet kende met gemiddeld ~5% fout.**
- **De zwakke plek zit niet in het rekenwerk maar in de data.** Hoe lang een kanaal doorwerkt (adstock) en hoe snel het verzadigt (saturation) kon het model uit deze data niet leren. Daar staan dus onze aannames vooraf. Radio, buitenreclame en YouTube varieerden te weinig in de tijd om hun effect scherp te bepalen.
- **Er is geen experiment gedaan.** Het model ziet samenhang in de tijd, geen bewezen oorzaak. Vooral bij Google Search (merkzoeken) kan dat het effect te hoog maken.

## 1. Data

**Bron:** 3 aangeleverde bestanden in `data/udenhout/raw/`:
- online media-export;
- Excel met leads, offline media en facturen;
- overige variabelen per week.

**Resultaat:** 156 weken (2 januari 2023 t/m 22 december 2025), landelijk, één rij per week: `data/udenhout/model/udenhout_weekly.csv`. Het script is `scripts/prepare_udenhout.py`; elke wijziging staat in `wijzigingslog.md`.

**Belangrijkste reparaties en waarom:**

| Wat | Ingreep | Waarom het ertoe doet |
|---|---|---|
| 56 dubbele rijen | Verwijderd | Anders telt die mediabesteding twee keer |
| Testcampagne en testvestiging | Verwijderd | Geen echte marketing en geen echte leads |
| Typfout Google 12-02-2025 (bedrag ×100) | Gedeeld door 100 | Eén absurde week vertekende de verhouding merk/generiek volledig |
| Meta mist 5–18 aug 2024 | Aangevuld uit het factuurverschil | Facturen zijn leidend (keuze gebruiker) |
| Radio 2024-W43/W44 in duizenden | ×1000 | Eenheidsfout in de export |
| Week 2–8 juni 2025 zonder leads | Gemiddelde van de buurweken plus indicator `ontbrekende_leadweek` | De software kan niet met een lege uitkomst rekenen; de indicator laat het model die week apart behandelen |
| Weken die op zondag begonnen | Een dag opgeschoven | Alle bronnen op maandag als weekstart |

**Keuzes in het model:**

- **Uitkomst:** alle CRM-leads (alle bronnen, zonder de testvestiging). *Alternatief:* alleen online leads. Dan vallen showroom- en telefoonleads weg die wel door radio of buitenreclame kunnen komen.
- **Google Search merk en generiek samengevoegd.** Na de typfout-reparatie bewogen ze voor 98% gelijk op (VIF 27; VIF meet hoeveel twee variabelen elkaars informatie herhalen). Het model kan ze dan niet uit elkaar houden. *Gevolg:* we kunnen geen apart advies over merkzoeken geven.
- **AutoScout24 en Marktplaats samengevoegd als `occasionplatforms`.** Zelfde soort kanaal en zelfde reden.
- **Websitebezoeken weggelaten.** Bezoek ligt tussen media en lead in (een mediator). Neem je het op, dan "steelt" het het effect van de media.
- **Nieuwsbrief als organisch kanaal.** Er is geen mediabudget, dus geen kosten per lead.
- **Leaseprijsindex weggelaten in het eindmodel (variant B).** Zie paragraaf 4.

## 2. Modelopbouw

| Onderdeel | Keuze | Standaard of bewust? |
|---|---|---|
| Model | pymc-marketing MMM, één landelijke reeks | Bewust: 6 vestigingen is te weinig voor een regiomodel |
| Uitwerking in de tijd (adstock) | Geometrisch: effect neemt elke week met een vast percentage af. Maximaal 18 weken. | Standaard van agent-mmm; één gedeelde maximumlengte, omdat de pymc-backend geen lengte per kanaal ondersteunt |
| Verzadiging (saturation) | Logistisch: elke extra euro levert minder op | Standaard |
| Seizoen | 2 Fourier-golven per jaar (vloeiende jaarlijkse golf) | Standaard; 3 golven getest in variant C, niet beter |
| Trend | Rechte lijn `trend` (0 → 1) | Bewust: de pymc-backend negeert de trendinstelling uit de spec, daarom een eigen kolom |
| Feestdagen | Indicator `kerstperiode` (weken vanaf 15–28 december) | Bewust, om dezelfde reden: de feestdageninstelling wordt genegeerd |
| Overige stuurvariabelen | Bestedingen concurrent, voorraad occasions, showroomactie (aan/uit), indicator ontbrekende week | Bewust gekozen met de gebruiker |

**Let op bij hergebruik:** pymc-marketing schaalt de stuurvariabelen niet. Daarom hebben we de continue variabelen zelf geschaald (`*_geschaald`: gecentreerd en gedeeld door het bereik). Zonder die schaling gaf de controle vooraf ±40 miljoen leads per week.

## 3. Aannames vooraf (priors)

Een prior is wat het model vooraf aanneemt, vóór het de data ziet. We zijn uitgegaan van de catalogus van agent-mmm en hebben een paar dingen bewust aangepast (`scripts/priors_udenhout.py`):

| Aanpassing | Van → naar | Waarom |
|---|---|---|
| Breedte van het effect per stuurvariabele | Eén gedeelde breedte (0,5) → per variabele 0,15–0,5 | Een gedeelde breedte gaf onmogelijke uitkomsten |
| Breedte van het media-effect | × 0,5 | Vooraf verwacht media-aandeel van ~60% naar ~30%; bij een autodealer met veel vaste klanten is 15–40% gangbaar |
| Startniveau, seizoensgolf, ruis | Krapper | De standaard gaf in ~19% van de gesimuleerde weken een negatief aantal leads |

**Controle vooraf (prior predictive check):** we lieten het model weken simuleren met alleen de aannames, nog zonder naar de echte leads te kijken.
- Uitkomst: 90% van de gesimuleerde weken lag tussen ~270 en ~2.150 leads. De echte weken lagen tussen 843 en 1.595.
- Alle echte weken vielen binnen die band.
- Nog 1,8% negatieve weken.
- Media verklaren vooraf 14%–56% van de leads.

Ruim genoeg om de data het werk te laten doen, en geen onzin.

## 4. Varianten en validatie

We hebben drie varianten vergeleken met **time-slice cross-validation**. Het model wordt getraind tot een bepaald moment en moet dan het volgende kwartaal voorspellen. Dat herhalen we 4 keer (folds), elke keer een kwartaal verder.

| Variant | Verschil | Gemiddelde fout per week (MAPE) |
|---|---|---|
| A | Basis, met leaseprijsindex | 6,6% (systematisch 8–9% te hoog in Q2–Q3 2025) |
| **B** | **Zonder leaseprijsindex** | **5,2%** |
| C | 3 seizoensgolven in plaats van 2 | 6,5% |

**Waarom B?**
- B voorspelt het best en heeft de scheefheid in 2025 niet.
- De leaseprijsindex had in 2025 een sprong (eenheid ×100, gerepareerd). Ook na de reparatie trok de index het niveau in 2025 scheef.
- *Gevolg:* het model houdt geen rekening met de leaseprijs. Gaat de leaseprijs in 2027 hard omhoog, dan neemt de trend of de basislijn dat op.

**Fold-uitkomsten variant B:**

| Fold | Testkwartaal | Fout per week (MAPE) | Divergenties | max R-hat | min ESS |
|---|---|---|---|---|---|
| 1 | 30-12-2024 – 24-03-2025 | 5,2% | 0 | 1,004 | 1366 |
| 2 | 31-03-2025 – 23-06-2025 | 4,1% | 0 | 1,005 | 1371 |
| 3 | 30-06-2025 – 22-09-2025 | 8,0% | 0 | 1,005 | 1267 |
| 4 | 29-09-2025 – 22-12-2025 | 3,7% | 0 | 1,003 | 1226 |

**Waarom we hier op MAPE sturen en niet op R²:** de R² (welk deel van de schommelingen het model verklaart) is per testkwartaal vaak negatief (gemiddeld −0,09). Binnen 13 weken schommelen de leads weinig. Dan is een paar procent fout al groot vergeleken met die kleine spreiding, en zakt R² onder nul. De fout in leads zelf (MAPE ~5%) is voor een weekvoorspelling goed.

**Stabiliteit per kanaal over de folds:**
- Occasionplatforms is stabiel: € 27–31 per lead.
- Google Search schommelt tussen € 33 en € 49.
- Radio springt tussen € 296 en € 706. Het model weet bij radio vooral dát het duur is, niet hoe duur.

## 5. Het eindmodel

Na de keuze voor B is het eindmodel op **alle 156 weken** gefit. Er is geen weggehouden periode; de betrouwbaarheid komt uit de cross-validation hierboven. Instellingen: 2000 trekkingen na 3000 opwarmstappen, 4 rekenrondes, target_accept 0,97.

**Het rekenwerk is betrouwbaar gegaan.**

| Controle (term) | In gewone taal | Uitkomst | Norm |
|---|---|---|---|
| Divergenties | Vloog het rekenwerk ergens uit de bocht? | 0 | 0 |
| R-hat (rank-genormaliseerd) | Komen de 4 rekenrondes op hetzelfde uit? | max 1,003 | ≤ 1,01 |
| ESS bulk / tail | Genoeg bruikbare trekkingen voor het midden en de randen van de bandbreedtes? | ≥ 3.142 / ≥ 2.412 | ≥ 400 |
| MCSE | Hoeveel verschuiven de getallen door toeval in het rekenwerk zelf? | Verwaarloosbaar ten opzichte van de banden | klein |

**Passing:**
- Het gemiddelde model verklaart 74% van de schommelingen in leads per week (R² 0,74) en zit er gemiddeld 49 leads per week naast (MAPE 4,2%).
- Het rapport van agent-mmm noemt een R² van 0,375. Dat getal is per gesimuleerde reeks berekend, *inclusief* de toevallige ruis per week. Het is daardoor stelselmatig lager en niet te vergelijken met een gewone R². Wij rapporteren 0,74.

![Model tegen werkelijkheid](figures/fit_holdout.png)

**Opbouw van de leads:**

| Deel | Aandeel |
|---|---|
| Startniveau (intercept) | 57% |
| Stuurvariabelen (trend, kerst, voorraad, showroom, concurrent) | 7% |
| Seizoen | ~0% netto (golft over het jaar heen, telt op tot nul) |
| Media + nieuwsbrief | 35% |

**Basislijn** (alles behalve media): 65%. We zijn 90% zeker dat die tussen 49% en 79% ligt. Er zijn geen weken met een negatieve basislijn.

**Wat heeft het model van de data geleerd?** De **contraction** zegt hoeveel smaller de onzekerheid is geworden ten opzichte van de aanname vooraf. Onder 0,2 heeft de data vrijwel niets toegevoegd.

| Parameter | In gewone taal | Contraction | Oordeel |
|---|---|---|---|
| `saturation_lam` | Hoe snel een kanaal verzadigt | 0,03 | Aanname, geen bevinding |
| `adstock_alpha` | Hoe lang een kanaal doorwerkt | 0,13 | Aanname, geen bevinding |
| `saturation_beta` | Hoe groot het media-effect is | 0,33 | Deels geleerd |
| `gamma_control` | Effect stuurvariabelen | 0,91 | Goed geleerd |
| `gamma_fourier` | Seizoen | 0,96 | Goed geleerd |

**Wat betekent dit?**
- De *grootte* van het media-effect komt deels uit de data. De *vorm* (doorwerking en verzadiging) komt uit onze aannames.
- De kosten per extra lead en de budgetverschuiving hangen juist van die vorm af. Dat is de tweede reden voor de voorzichtige stap (±25%).

## 6. Resultaten per kanaal

**Per jaar**, gemiddelde over 2023–2025, met de 90%-band. "Kosten per lead" is uitgaven / leads door het kanaal. "Per extra lead" is de prijs van een lead bij 10% meer uitgaven.

| Kanaal | Uitgaven/jaar | Leads/jaar (90%-band) | Kosten per lead (90%-band) | Per extra lead (90%-band) |
|---|---|---|---|---|
| occasionplatforms | € 242.105 | 8.154 (5.029 – 11.248) | € 30 (€ 22 – € 48) | € 71 (€ 36 – € 343) |
| google_search | € 273.373 | 7.985 (1.472 – 15.620) | € 34 (€ 18 – € 186) | € 82 (€ 42 – € 491) |
| display | € 57.991 | 1.051 (101 – 2.543) | € 55 (€ 23 – € 574) | € 85 (€ 37 – € 815) |
| meta | € 190.083 | 3.037 (363 – 6.652) | € 63 (€ 29 – € 524) | € 94 (€ 43 – € 863) |
| youtube | € 35.361 | 261 (24 – 574) | € 135 (€ 62 – € 1.466) | € 210 (€ 99 – € 1.876) |
| buitenreclame | € 55.433 | 133 (8 – 374) | € 416 (€ 148 – € 6.694) | € 435 (€ 156 – € 6.974) |
| radio | € 146.506 | 214 (12 – 631) | € 684 (€ 232 – € 12.408) | € 770 (€ 258 – € 14.232) |
| nieuwsbrief | – | 612 (106 – 1.236) | – | – |

**Rekenregel:** het model rekent in "leads per euro". Kosten per lead is daar 1 gedeeld door, dus de onderkant en bovenkant van de band wisselen van plaats.

**Hoe lees je dit?**
- Alleen bij occasionplatforms is de band smal genoeg om stellig te zijn.
- Bij Google Search loopt de band van zeer goedkoop tot matig. Dat is de onzekerheid over merkzoeken.
- Bij radio en buitenreclame liggen zelfs de gunstigste waarden ruim boven de online kanalen.

![Kosten en opbrengst per kanaal](figures/roas.png)
![Verzadigingscurves](figures/response_curves.png)

## 7. Budgetscenario's

De optimalisatie houdt het totaalbudget gelijk en beperkt per kanaal hoeveel het mag veranderen. Elke stap kreeg zijn eigen grens. Uitkomsten per jaar, met de 90%-band:

| Stapgrootte | Extra leads per jaar | Kans beter dan nu |
|---|---|---|
| Klein (±10%) | +310 (+40 – +620) | 99% |
| Gemiddeld (±25%) | +690 (+40 – +1.470) | 98% |
| Groot (±50%) | +1.210 (+400 – +2.170) | 99% |
| Agressief (0–2×) | +2.020 (+570 – +3.850) | 99% |

**De software raadt "groot" aan; wij adviseren "gemiddeld".** Reden: de verzadigingscurves rusten op aannames (paragraaf 5), en "groot" halveert radio op basis van een effect dat de data niet scherp kon meten. "Agressief" rekent bovendien buiten de bestedingen die ooit zijn voorgekomen.

Volledige uitvoer: `budget/budget_report.md`.

## 8. Experimenten

We hebben gesimuleerd hoe gevoelig een regiotest met 3 testvestigingen tegen 3 controlevestigingen is. Dat deden we met nep-tests op de historische leads per vestiging. Uitkomst:
- Na 8 weken is het kleinste effect dat we betrouwbaar zien ~6% van de leads (de MDE: minimum detectable effect).
- Radio zou ~2,9% van de leads moeten opleveren om zijn geld waard te zijn. Dat valt onder de 6% en is met deze test dus niet te meten.
- Google Search (verwacht ~13%) is wel te meten.

**Besluit:** geen test in 2027. Radio en buitenreclame krijgen vaste aan/uit-blokken, zodat het model eind 2027 schone variatie heeft.

**Let op:** de automatische krachtberekening van agent-mmm gaf ~1% MDE. Die is te optimistisch, omdat de samenhang tussen voor- en testperiode per vestiging (rho) bij 6 ongelijke vestigingen op 1,0 uitkomt. Details: `testplan_udenhout.md`.

## 9. Beperkingen

1. **Geen experiment.** Andere verdelingen van het krediet passen deze data bijna net zo goed. De gerapporteerde verdeling is de verdeling die onze aannames het meest waarschijnlijk vonden.
2. **Adstock en verzadiging zijn aannames** (contraction < 0,2).
3. **Merk- en generiek zoeken zijn samengevoegd.** We kunnen geen apart oordeel geven over merkzoeken, en "vangt vraag af die door andere media ontstaat" blijft mogelijk.
4. **De leaseprijs zit niet in het model.**
5. **Het model is landelijk.** Er zijn geen uitspraken per vestiging mogelijk.
6. **Het is fictieve proefdata.** Het rapport toont de werkwijze, niet de werkelijkheid van Van den Udenhout.

## 10. Opnieuw draaien

```bash
.venv-mmm/bin/python scripts/prepare_udenhout.py        # data
.venv-mmm/bin/python scripts/priors_udenhout.py         # aannames
.venv-mmm/bin/python scripts/prior_predictive_check.py  # controle vooraf
# fit via /mmm-model-doorrekenen (profiel final), daarna /mmm-model-controleren en scripts/cv_time_slice.py
```

- **Spec:** `data/udenhout/spec.yaml`
- **Rekenresultaat:** `mmm-workspace/runs/2026-12-06_udenhout_final_B/model.nc (niet in git)` (xarray DataTree)
- **Data-vingerafdruk:** `a46f977d23d03944`

**Volgende modelronde (januari 2028):**
- Data t/m 2027 toevoegen en de aan/uit-blokken van radio en buitenreclame meenemen.
- Kijken of de contraction van `adstock_alpha` en `saturation_lam` stijgt.
- Dan opnieuw beslissen over de stap naar "groot".

| Actie | Eigenaar | Datum |
|---|---|---|
| Weekdata (leads, uitgaven per kanaal) blijven aanleveren in hetzelfde formaat | Data-analist | doorlopend, check 30-06-2027 |
| Tussenstand: werkelijke leads tegen de modelverwachting | Data-analist | 31-07-2027 |
| Model opnieuw draaien op data t/m 2027 | Data-analist | 31-01-2028 |
