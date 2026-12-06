---
name: mmm-datakwaliteit
description: |
  Beoordelen of een dataset een MMM kan dragen, en de audit lezen die daar uitspraak over doet. Gebruik bij het beoordelen of data klaar is, het controleren van de minimumeisen, het lezen van bevindingen uit de audit, het onderzoeken van collineariteit, schaarse of vlakke kanalen, te weinig historie of problemen met een panel, of de vraag of je met de beschikbare data überhaupt moet modelleren.
---

# Datakwaliteit voor een MMM

De audit beantwoordt één vraag: **kan deze data de effecten aanwijzen die we straks zeggen te hebben
gemeten?** Niet "is het schoon": schone data kan totaal nietszeggend zijn, en rommelige data kan
prima volstaan.

```bash
/mmm-data-analyseren
```
```python
from mmm_ai.data_audit import run_audit
findings = run_audit(spec)      # -> mmm-workspace/audit/audit_report.md
```

De audit loopt in zes groepen, op zo'n volgorde dat een vroege fout de latere controles zinloos maakt:
**afspraken → vorm → integriteit → onderscheidbaarheid → signaal → betekenis.**

---

## 1. Minimumeisen

| Eis | Harde ondergrens | Ruim voldoende | Waarom |
|---|---|---|---|
| Periodes | 52 | 104+ | Eén jaar laat je het seizoen fitten; twee laten je het valideren |
| Waarnemingen per parameter | 5 | 10+ | Daaronder antwoorden de priors, niet de data |
| Kanalen | 1 | 3–8 | Meer kanalen, meer parameters, niet meer data |
| Detailniveau (granularity) | maand | **week** | Dag is ruis per weekdag; maand kan carryover niet aanwijzen |
| Geo's (panel) | 5 | 20+ | Pooling heeft genoeg eenheden nodig om het verschil tussen geo's te schatten |

**Het parameterbudget is de controle die mensen overslaan.** Elk kanaal kost ruwweg drie parameters
(verval, steilheid van de saturation, schaal) en brengt geen nieuwe waarnemingen mee. 104 weken met
10 kanalen en 8 Fourier-termen is ongeveer 3 waarnemingen per parameter. Het model fit nog steeds,
convergeert, en geeft zeker ogende getallen, die vooral de priors weerspiegelen.

Een geo-panel is de goedkoopste uitweg: 20 geo's × 104 weken is 2.080 waarnemingen, en verschillen in
mediadruk tussen regio's zijn echte informatie.

---

## 2. Afspraken (contract)

Elke kolom die de spec noemt, moet bestaan en numeriek zijn.

Niet-numerieke kolommen komen meestal door valutatekens, scheidingstekens voor duizendtallen of
`"NULL"`-teksten. Los het op bij de bron. `pd.to_numeric(errors="coerce")` maakt van onleesbare rijen
NaN, en een slordige invulling maakt daar nul van: dan verzin je periodes zonder spend.

De audit noemt ook **numerieke kolommen die wel in het bestand staan maar niet in de spec**. Bekijk
ze allemaal: een weggelaten verklarende factor blijft niet weg, hij wordt toegeschreven aan wat ermee
samenhangt.

---

## 3. Vorm

* **Een volledige kalender.** Adstock rekent over opeenvolgende posities, dus een ontbrekende week
  maakt de carryover stilletjes korter voor alles erna.
* **Het opgegeven detailniveau klopt met de afstand tussen de datums.** Elke halfwaardetijd, `l_max`
  en carryover-prior is in periodes uitgedrukt; een verkeerd detailniveau schaalt ze allemaal tegelijk
  verkeerd.
* **Geen dubbele sleutels.** Dubbele periodes tellen spend en target dubbel.
* **Een rechthoekig panel.** Elke cel (geo, datum) moet bestaan. pymc-marketing en Meridian vullen
  er geen in.

`mmm_ai.data_prep.reindex_complete()` voegt ontbrekende cellen toe als **NaN, niet als nul**: wat ze
betekenen is een beslissing, geen standaard.

---

## 4. Integriteit

| Bevinding | Wat het betekent | Reactie |
|---|---|---|
| Ontbrekende spend | Meestal echt nul | Vul in met 0 |
| Ontbrekende target | Periode onbruikbaar | Verwijder de rij; vul een target nooit in |
| Ontbrekende prijs/distributie | De toestand bleef hetzelfde | Vul vooruit in (forward-fill) |
| Negatieve spend | Een creditnota in de verkeerde periode | Terugzetten naar de oorspronkelijke periode, niet afkappen |
| Uitschieters in de target (\|z\| > 4) | Een actie, een voorraadtekort, een fout of een echte piek | Verklaar elk ervan voordat je beslist |
| Structurele breuk | Herlancering, prijswijziging, pandemie, wissel van tracking | Indicator, opsplitsen, of een intercept die in de tijd varieert |
| Scheve target | Zware staarten | StudentT-likelihood of een log-link, niet verwijderen |

**Nooit zomaar alles `fillna(0)`.** Een ontbrekende target op nul zetten verzint een periode zonder
verkoop; een ontbrekende prijs op nul zetten verzint een weggeefactie. `suggest_imputation(spec, df)`
stelt per kolom een regel voor op basis van de opgegeven rollen; bekijk die voordat je hem toepast.

**Markeer uitschieters, verwijder ze niet.** Een piek is een datapunt met een verklaring erbij.
Verwijderen gooit beide weg, en trekt het model naar het gewone: precies de situatie waar een
budgetoptimizer van weg zal duwen.

---

## 5. Onderscheidbaarheid: het deel dat bepaalt of het antwoord iets betekent

### Collineariteit

| Signaal | Drempel | Gevolg |
|---|---|---|
| Onderlinge correlatie | \|r\| > 0,8 | Het model kan de twee niet scheiden; de verdeling is de mening van de prior |
| VIF | > 5 waarschuwing, > 10 kritiek | Coëfficiënt instabiel; kleine wijzigingen in de data laten de ROAS slingeren |

**Collineariteit is geen hinder die je weg-regulariseert.** Het betekent dat de informatie die je
nodig hebt niet in de data zit. Opties, op volgorde:

1. **Voeg** de kanalen die altijd samen bewegen **samen** en meld één eerlijk getal.
2. **Doorbreek de samenhang** met bewust ander flightingpatroon, of met verschillen tussen regio's.
3. **Experimenteer**: de enige manier om variatie te maken die los staat van het mediaplan.
4. Maak de priors breder en zeg dat de verdeling een aanname is.

### Vlakke en constante kanalen

Een constante kolom valt helemaal samen met de intercept en bevat geen enkele informatie. Een bijna
constante (CV < 0,15) is nauwelijks beter: de coëfficiënt wordt door de prior bepaald, en de
saturation-curve bij nul, precies waar een budgetoptimizer kijkt als hij overweegt het kanaal te
schrappen, is pure extrapolatie.

Kanalen die altijd aan staan (brand search, langlopende affiliate) zitten hier permanent. Die hebben
een experiment nodig, geen beter model.

### Parameterbudget

De audit meldt direct het aantal waarnemingen per parameter. Onder 10 doen de priors waarschijnlijk
het meeste werk; onder 5 zeg je dat uitdrukkelijk in het rapport.

---

## 6. Signaal

**Beweegt de target?** Een CV onder 0,05 betekent dat er niets is wat media kunnen verklaren, en het
model geeft de priors terug.

**Correlatie met vertraging.** De audit meldt per kanaal de correlatie met de target zonder
vertraging en bij de beste vertraging. Twee nuttige patronen:

* Beste correlatie bij een positieve vertraging (spend loopt voor op de target) → zorg dat `l_max` zo
  ver reikt. Een kanaal hoog in de funnel lijkt zonder vertraging los te staan van de target en wordt
  makkelijk afgeschreven.
* Beste correlatie bij een *negatieve* vertraging (de target loopt voor op de spend) → omgekeerde
  oorzaak. Budgetten als percentage van de omzet, of bieden op een ROAS-doel, geven dit. Geen
  modelinstelling lost het op; zie `mmm-oorzaak-en-gevolg`.

Een negatieve correlatie in dezelfde periode is meestal eerst een dataprobleem (spend gedateerd op
factuur in plaats van levering), en pas daarna een mediaprobleem.

**Seizoen.** Een sterkte onder 0,05 betekent dat Fourier-termen ruis fitten; verlaag de orde. Boven
0,5 strijden seizoen en media hard om dezelfde variatie zodra campagnes met het seizoen meelopen, en
benoemde vlaggen voor gebeurtenissen werken dan beter dan meer Fourier-termen.

---

## 7. Betekenis: betekenen de getallen wat ze beweren?

**Kosten per eenheid blootstelling.** Deel spend door impressions per periode. Echte veilingprijzen
bewegen; ze bewegen geen factor tien tussen het 5e en 95e percentiel. Een wild bereik betekent dat
spend en levering op verkeerde datums zijn gekoppeld, of op een half gevulde feed: een datafout die
het model trouw omzet in een kanaaleffect.

Periodes met spend maar zonder blootstelling leren het model dat het kanaal niets doet. Periodes met
blootstelling maar zonder spend zijn gratis levering, een compensatie of een kapotte koppeling; is het
echt gratis, dan is het organisch, en bij nul kosten bestaat er geen ROAS.

**Dekking van confounders.** De audit kijkt of prijs/acties en distributie erin zitten.

> Prijs weglaten is de meest voorkomende oorzaak van een te hoge media-ROAS in retail en FMCG. Acties
> en media worden samen gepland, dus het effect van de actie gaat naar wat ernaast liep.

**Dekking met experimenten.** Kanalen zonder incrementaliteitstest rusten alleen op
waarnemingsdata. Dat blokkeert niet, maar die kanalen verdienen in het rapport bredere marges dan de
geteste.

---

## 8. Het oordeel lezen

| Oordeel | Betekenis | Doe |
|---|---|---|
| **PASS** | Geen blokkerende fouten, weinig waarschuwingen | Ga door; houd de waarschuwingen in het DS-rapport |
| **WARN** | Geen blokkades, wel meerdere waarschuwingen | Ga door, met een vastgelegd besluit per waarschuwing |
| **FAIL** | Blokkerende fouten | Los ze op. Een model op FAIL-data is geen zwakker model, het is een fout model |

Blokkerende fouten: verplichte kolommen ontbreken; niet-numerieke modelkolommen; minder dan 52
periodes; dubbele sleutels; een niet-rechthoekig panel; een constant kanaal; VIF > 10; negatieve
spend; een detailniveau dat niet klopt; een target die niet varieert.

---

## 9. Als de data geen MMM kan dragen

Zeg het. De alternatieven zijn beter dan een model waar niemand op zou moeten handelen:

| Probleem | Alternatief |
|---|---|
| < 52 periodes | Wachten, een geo-panel bouwen, of intussen experimenten draaien |
| Eén kanaal heeft vrijwel alle spend | Experimenten op dat kanaal; een MMM voegt weinig toe |
| Alle kanalen lopen volledig gelijk op | Verander een kwartaal bewust het flightingpatroon, en modelleer daarna |
| Helemaal geen variatie in spend | Alleen experimenten |
| De target wordt niet consequent gemeten | Eerst de meting op orde; anders fit het model de meetwijziging |

In week twee zeggen "de data kan dit niet beantwoorden, dit zou wel helpen" is een betere uitkomst
dan in week tien een zeker maar fout antwoord leveren.

---

## 10. Van audit naar verbeterplan

De audit zegt wat er mis is; de adviseur zegt wat je eraan doet, nu en de volgende keer.

```python
from mmm_ai.data_advisor import run_advisor
tips = run_advisor(spec, findings, df=df)   # -> mmm-workspace/audit/data_quality_tips.md
```

Elke tip heeft **bewijs** (uit de audit), **waarom het telt**, **nu** (oplossing voor dit model) en
**voortaan** (verandering in de dataverzameling). Hij noemt ook **beter gebruik van de dataset**:
geo-kolommen die zijn opgeteld, leveringsmaten naast spend, prijs- of distributiekolommen die niet
worden gebruikt. Laat eerst de kritieke tips zien, dan de kansen, en bied daarna de checklist voor de
dataverzameling aan wie de feeds beheert.

De tips die over verversingen heen het meest opleveren, wat de audit ook zegt:

- **Eén bron per kanaal voor spend en levering**, op leverdatum, niet op factuurdatum.
- **Expliciete nullen** voor stille periodes, zodat een lege cel altijd "ontbreekt" betekent.
- **Ruwe exports bewaren**: platforms passen historie aan en verwijderen die.
- **Een logboek met datums**: lanceringen, prijswijzigingen, storingen, wijzigingen in tracking.
- **Een register van experimenten** met lift, standaardfout, spend, datums en geo's.
- **Geplande variatie**: gespreid flightingpatroon of geo-splitsingen, zodat kanalen niet meer samen
  bewegen.

Tips veranderen de opzet (een geo-panel, een nieuwe KPI, extra controls). Bespreek ze; pas er nooit
een toe op de data of de spec zonder akkoord van de gebruiker.

---

## Verwante skills

`mmm-dataset-bouwen` voor het bouwen en repareren van de dataset;
`mmm-kanaaltypen` voor wat elke kolom zou moeten zijn;
`mmm-oorzaak-en-gevolg` voor welke variabelen er überhaupt in horen;
`mmm-validatie` voor het testen van het model dat de data kan dragen.
