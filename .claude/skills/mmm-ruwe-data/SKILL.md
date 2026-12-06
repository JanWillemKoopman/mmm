---
name: mmm-ruwe-data
description: |
  Wijs worden uit ruwe, rommelige, ongestructureerde marketingdata voordat het een modeldataset wordt. Gebruik als je een map met exports krijgt, een gedeelde schijf, of bestanden die niemand helemaal kan uitleggen: exports van platforms op verschillende detailniveaus, werkmappen van finance, CRM-extracten, met de hand bijgehouden actiekalenders. Behandelt het doorlichten van onbekende bestanden, het afleiden van datumformaten en detailniveau, het indelen van kolommen, het koppelen van campagnenamen aan kanalen, het afstemmen met finance, en de vragenlijst die beantwoord moet zijn voordat iets ervan te vertrouwen is.
---

# Ongestructureerde marketingdata begrijpen

Echte MMM-projecten beginnen niet met een nette CSV. Ze beginnen met een map met een export van Meta,
drie rapporten uit Google Ads op verschillende detailniveaus, een extract uit GA4, een werkmap van
finance met samengevoegde kopcellen, een actiekalender die iemand met de hand bijhield, en twee
bestanden die niemand kan uitleggen.

De verleiding is om te beginnen met koppelen. Weersta die. **De waardevolste uitvoer van deze stap is
een lijst met vragen**, en de op een na waardevolste is een geschreven verslag van wat elk bestand
eigenlijk is. Koppelingen die worden gemaakt voordat die er zijn, worden drie weken later stilletjes
opnieuw gedaan, nadat er al een model op is gebouwd.

---

## 1. Het leidende principe

**Elke bewerking is een bewering over wat er gebeurde.**

| Bewerking | Bewering |
|---|---|
| `fillna(0)` | In die periode was er geen activiteit |
| `fillna(method="ffill")` | De laatst bekende toestand bleef zo |
| `mean()` bij samenvoegen | De variabele is een verhouding |
| `sum()` bij samenvoegen | De variabele is een hoeveelheid |
| een rij weglaten | Die periode is nooit gebeurd |
| tekst omzetten naar getallen | Alles wat niet te lezen was, was nul |

Geen van deze is fout. Allemaal zijn ze *soms* fout, en welke geldt is een feit over het bedrijf, niet
over de data. Daarom is deze stap vooral een gesprek.

---

## 2. Eerst doorlichten, dan plannen

```python
from mmm_ai.discovery import discover, render_discovery_report

report = discover("data/raw")        # read-only: reads everything, changes nothing
print(render_discovery_report(report))
```

Per bestand stelt dit vast:

* **De datumkolom en het ene formaat waarin hij te lezen is.** Eén formaat op de hele kolom
  toepassen is belangrijker dan het klinkt: element voor element lezen maakt van `05/06/2022` 6 mei en
  van `19/06/2022` 19 juni *in dezelfde kolom*, en husselt zo de kalender door elkaar zonder fout of
  waarschuwing. Is elke dag van de maand 12 of lager, dan is de volgorde echt niet uit het bestand af
  te leiden en wordt het een vraag.
* **Het detailniveau** (dag, week, maand), uit de meest voorkomende afstand tussen datums, met een
  score voor consistentie. Een lage score betekent ontbrekende periodes.
* **De vorm**: één rij per periode (breed), één rij per campagne per dag (lang), of een tabel zonder
  datums om iets op te zoeken. Dat bepaalt of het bestand moet worden samengevoegd en gedraaid voordat
  het te koppelen is.
* **Een betekenisrol per kolom**, met een zekerheid en een reden. Alles onder 50% zekerheid wordt een
  vraag in plaats van een aanname.
* **Valuta, dubbele rijen, constanten, negatieve waarden, en tekst die eigenlijk getallen zijn.**

Over de bestanden heen stelt het vast: het detailniveau voor het model, het venster waarin de bronnen
overlappen, en de kandidaten om te koppelen met hun aantal overlappende rijen.

---

## 3. Wat de doorlichting vangt en mensen missen

**Geld als tekst.** `"£1,234.50"` en `"(2,000)"` komen heel vaak voor in exports van finance. Een
slordige `to_numeric(errors="coerce")` maakt er nullen van, die het model leest als "het kanaal stond
uit" in plaats van "we konden dit niet lezen".

**Verhoudingen die op geld lijken.** CPC, CPM, CPA, ROAS, CTR. Een verhouding kan geen adstock of
saturation dragen en mag nooit invoer voor een kanaal zijn. Is de verhouding alles wat je hebt, vraag
dan de teller en de noemer apart op.

**De grofste bron trekt het detailniveau omlaag.** Eén maandelijks TV-plan tussen wekelijkse bronnen
maakt dit geen maandmodel, het maakt het TV-bestand een probleem om op te lossen. Een maandtotaal
gelijk over de weken verdelen verzint variatie die het model voor echt aanziet; alles per maand
modelleren gooit driekwart van de waarnemingen weg. Vraag om een zendschema, een spotlog of
flightdatums.

**Overlap, niet dekking.** Een mediabestand over drie jaar gekoppeld aan een verkoopbestand over acht
maanden is een model van acht maanden. Mensen worden hier steeds op het verkeerde moment door
verrast.

**Regionamen die niet overeenkomen.** `GB-LON` in het ene bestand en `London` in het andere heeft een
vertaaltabel nodig. Een koppeling over niet-overeenkomende sleutels laat stilletjes rijen vallen en
vertekent wat overblijft.

---

## 4. De vragenlijst

Deze moet een mens beantwoorden. Ze zijn niet af te leiden, en gokken naar welke dan ook levert een
model op dat fout is op een manier die geen diagnose vangt.

### Blokkerend: zonder deze gaat niets verder

1. **Welke beslissing gaat dit ondersteunen, wanneer, en wat zou er veranderen als het antwoord anders
   uitviel?** Dit bepaalt de benodigde precisie, het detailniveau van de kanalen, en of een MMM
   überhaupt het juiste instrument is.
2. **Welke kolom is de target, en is die bruto of netto** van retouren, btw en kortingen? Bruto omzet
   modelleren en netto ROAS melden overschat elk kanaal met het retourpercentage.
3. **Welke hiervan zijn betaalde media, welke organisch, en welke zakelijke knoppen** (prijs, actie,
   distributie, lanceringen)? Rollen bepalen de opbouw, en een organisch kanaal met een ROAS is een
   categoriefout die geen diagnose vangt.
4. **Is er ooit een kanaal getest?** Ook informeel. Ook met een tegenvallende uitkomst. Eén bruikbare
   meting verankert de hele decompositie.
5. **Bij lange bestanden: welke kolom geeft het kanaal aan, en welke rijen moeten eruit?**
   Testcampagnes, intern verkeer, geannuleerde orders, aankopen door medewerkers.
6. **Wat betekenen dubbele rijen**: echte herhalingen om op te tellen, aanpassingen waarbij de
   nieuwste wint, of een fout in de export?

### Opbouw

7. **Geeft de datum de levering aan, de boeking of de facturatie?** Adstock is een bewering over
   wanneer een impressie landde. Factuurdatums kunnen weken van de levering af liggen.
8. **Op welke dag begint de week, per bestand?** Een mediaweek die op maandag begint naast een
   verkoopweek die op zondag begint, verschuift de spend een dag en ziet eruit als een schijnbare
   vertraging.
9. **Per kanaal: staat het altijd aan, en is de spend wezenlijk gevarieerd?** Een kanaal dat nooit
   varieert, is uit waarnemingen niet te meten, wat het model ook meldt.
10. **Als zowel spend als blootstelling bestaan, welke moet de transformatie sturen?** Bij
    veilingkanalen die op efficiëntie worden ingekocht, is blootstelling de betere invoer en blijft
    spend voor de ROAS.
11. **Wat is deze kolom?** Voor alles wat niet of zwak is ingedeeld. Een onverklaarde kolom is een
    ontbrekende control of een lek, en je kunt niet zien welke.

### Confounders en historie

12. **Beweegt de prijs in het venster, en hebben we die?** Beweegt de prijs zonder control, dan
    krijgen media de eer van acties. Dit is de meest voorkomende bron van een opgeblazen ROAS in retail
    en FMCG.
13. **Is er een maat voor distributie, aantal winkels of beschikbaarheid?** Groei door winkels te
    openen ziet er precies zo uit als groei door reclame.
14. **Wat gebeurde er in dit venster dat niet in de data staat?** Een rebranding, een
    sitemigratie, een wijziging in tracking, een voorraadtekort, een nieuwe concurrent, een pandemie.
    Structurele breuken verklaren meer variatie dan de meeste kanalen en worden anders opgeslokt door
    het kanaal dat toevallig op dat moment bewoog.
15. **Zijn er meerdere valuta's, en tegen welke koers moeten ze worden omgerekend, per wanneer?**
    Tegen de koers van vandaag omrekenen herschrijft de geschiedenis; tegen de transactiekoers
    omrekenen mengt koersbewegingen in de mediarespons.

---

## 5. Campagnenamen naar kanalen

```python
from mmm_ai.taxonomy import suggest_rules, build_taxonomy, render_taxonomy_report

rules  = suggest_rules(df["campaign_name"].unique())   # a draft to argue with
result = build_taxonomy(df, name_column="campaign_name", spend_column="spend", rules=rules)
```

In deze koppeling zit een verrassend groot deel van de fouten in een MMM, omdat hij één keer met de
hand wordt gemaakt, in een spreadsheet die niemand bewaart, en nooit meer wordt gecontroleerd.

**Niet-gekoppelde spend boven 1% is een fout, geen afrondingsverschil.** Elke niet-gekoppelde euro is
media die het model niet ziet maar waarvan het effect wel in de target zit, dus het belandt in de
baseline of bij het kanaal dat ermee samenhangt. Werk de lijst met niet-gekoppelde namen af op
volgorde van spend, niet alfabetisch.

**Splitsingen die de koppeling moeten overleven:**

* **Brand of generieke search.** Brand search levert meestal het minst extra op van het hele plan,
  generiek meestal juist veel. Samengevoegd geven ze een getal dat geen van beide beschrijft.
* **Prospecting of retargeting.** Retargeting bereikt mensen die al van plan waren te kopen; de
  gemeten ROAS ervan is het vaakst overschatte getal in elk mediaplan.
* **PMax blijft een eigen kanaal**, met het voorbehoud dat de coëfficiënt ruimte in search, shopping,
  display en video mengt, tenzij er een uitsplitsing is.

**Controleer de conflicten.** Waar twee regels dezelfde naam claimen, besliste de prioriteit, en
prioriteit is een getal dat iemand bewust had moeten kiezen in plaats van overnemen.

---

## 6. Afstemmen met finance

```python
from mmm_ai.reconciliation import reconcile_spend, render_reconciliation_report

rec = reconcile_spend(modelled_df, finance_df, finance_spend_column="media_cost")
```

Exports van platforms en het grootboek zijn het altijd oneens. De **vorm** van het verschil is de
diagnose:

| Patroon | Gebruikelijke oorzaak | Wat te doen |
|---|---|---|
| `constant_shortfall` | Bureaukosten, adserving, btw in het grootboek maar niet in de export | Kies bewust bruto of netto, en gebruik dezelfde basis in de gemelde ROAS |
| `constant_excess` | Dubbel geteld, of een verschil in valuta- of btw-basis | Zoek de campagnes die dubbel zijn geteld |
| `drifting` | Een kanaal halverwege toegevoegd en nooit gekoppeld, of een hernoemde campagne die wegvalt | Zoek de periode waarin het verloop begint, en kijk wat er toen startte |
| `timing_shift` | Het platform meldt levering, het grootboek facturatie | Stem af op leverdatum: deze bederft de carryover direct |
| `isolated_spikes` | Kortingen, creditnota's, compensaties, correcties | Verklaar elk ervan; strijk ze niet glad |
| `unstructured` | De twee bronnen meten niet hetzelfde | Controleer eerst de koppelsleutels opnieuw |

Een model waarvan finance de mediagetallen niet herkent, overleeft zijn eerste bespreking met de CFO
niet, en dat hoort ook zo: kan het model het geld niet verantwoorden, dan meet zijn ROAS iets anders
dan het geld.

**Laat het goedkeuren voordat het model wordt gebouwd, niet als de uitkomsten worden gepresenteerd.**

---

## 7. Volgorde van het werk

1. **Licht alles door.** Verander niets.
2. **Meld de blokkerende vragen.** Stop. Dit is een gesprek, geen stap.
3. **Koppel de campagnes aan kanalen** zodra de rollen en uitsluitingen zijn afgesproken.
4. **Stem af met finance** en laat de getallen goedkeuren.
5. **Koppel de bestanden**, op een afgesproken detailniveau en een afgesproken venster, met een
   vertaaltabel voor elke sleutel die er een nodig had.
6. **Bereid voor**: een volledige kalender, één expliciete invulregel per kolom, getoond voordat hij
   wordt toegepast.
7. **Audit** de gekoppelde dataset.
8. **Schrijf elke bewering op** die de pijplijn doet, zodat hij te verdedigen en opnieuw te draaien
   is.

Stap 1–4 kosten bij een MMM-project meestal het grootste deel van de doorlooptijd. Dat is geen teken
dat het project slecht loopt.

---

## Verwante skills

`mmm-dataset-bouwen` voor koppelen, valuta, kalenders en de techniek van invullen.
`mmm-datakwaliteit` voor het lezen van de audit en het beoordelen of de data klaar is.
`mmm-kanaaltypen` om te bepalen wat een kolom *is*.
`mmm-intakevragen` voor het volledige gesprek over de projectspec.
