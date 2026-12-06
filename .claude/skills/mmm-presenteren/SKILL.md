---
name: mmm-presenteren
description: |
  Presentaties voor stakeholders bouwen uit MMM-uitkomsten: opbouw van het deck per doelgroep, koppen schrijven, grafieken kiezen, sprekersnotities, en voorbereiden op de vragen die een zaal echt stelt. Gebruik bij het voorbereiden van een presentatie van MMM-uitkomsten aan een CMO, CFO, marketing ops, een bureau of een technische beoordelaar, als er om een deck of terugkoppeling wordt gevraagd, of als een set uitkomsten een beslissing moet worden.
---

# MMM-uitkomsten presenteren

Een deck mislukt op een van twee manieren. Het is een datadump (elke grafiek die de modelleur
interessant vond, in de volgorde waarin hij ontstond), of het is een conclusie zonder redenering,
waar het publiek terecht niet op wil handelen.

Wat overkomt is een **betoog**: een bewering, het bewijs ervoor, de eerlijke grenzen van dat bewijs,
en de beslissing die het ondersteunt.

---

## 1. Bouw het betoog vóór de dia's

```python
from mmm_ai.reports.deck import build_deck, write_deck, render_deck_markdown, AUDIENCES

deck = build_deck("cmo", company=..., tier=..., baseline_share=...,
                  contributions=..., reallocation=..., experiments=...)
write_deck(deck, base=".")        # mmm-workspace/reports/deck_cmo.md
```

De uitvoer is een **spec, geen opgemaakt bestand**. Dia voor dia: een kop, de ondersteunende
punten, een grafiekspecificatie met de boodschap, sprekersnotities, en de vraag die de dia oproept,
met het antwoord.

Dat is bewust. De inhoud is als tekst te beoordelen en er kan over worden gediscussieerd voordat
iemand tijd in de opmaak steekt, en een deck met een fout betoog opmaken is de duurste manier om
erachter te komen dat het fout is. Maak er daarna HTML, PowerPoint of Slides van (in deze
repository: een Claude-artifact, zie CLAUDE.md regel 11).

---

## 2. Koppen beweren iets

> "Display levert bij de huidige spend minder op dan het kost"

niet

> "Prestaties per kanaal"

Een categorielabel laat het publiek zelf de boodschap zoeken, en dan vinden ze een andere dan jij
bedoelde. Kan de kop geen zin met een werkwoord zijn, dan heeft de dia geen boodschap en moet hij
eruit.

Lees alleen de koppen, op volgorde. Samen moeten ze het hele betoog zijn. Zo niet, dan is het deck
een verzameling dia's en geen pleidooi.

---

## 3. Vier doelgroepen, vier betogen

Hetzelfde model levert vier verschillende decks. Schrijf er niet één met vier titels.

| | CMO | CFO | Marketing Ops | Data Science |
|---|---|---|---|---|
| **Het betoog** | Waar de volgende euro heen gaat | Wat de spend heeft opgeleverd | Wat er in het plan verandert | Hoe het is gebouwd en waar het zwak is |
| **Ze willen** | Een verdedigbare herverdeling | Een getal voor het plan, met zijn foutmarge | Uitvoerbare regels | Genoeg detail om het aan te vallen |
| **Ze vrezen** | Publiek horen dat hun kanaal niet werkt | Een getal dat volgend kwartaal verschuift | Een verandering die ze niet kunnen uitvoeren | Een structurele fout die pas na het rondsturen opduikt |
| **Toon** | Gewone taal | Afgestemd, marges geen punten | Concreet, noemt bedragen | Technisch, begint met de zwakte |
| **Zeg nooit** | Adstock, posterior, r-hat | "Ongeveer", een losse puntschatting | "Optimaliseer de mix" | "Het convergeerde prima" |

---

## 4. De dia's die hun plek verdienen

**De decompositie, eerst, altijd.** De baseline is alles wat er zonder reclame ook was gebeurd:
merkkracht, distributie, prijs, seizoen, bestaande vraag. Benoem hem uitdrukkelijk, want het publiek
denkt dat de hele balk media is. Elke latere onenigheid gaat terug op iemand die aannam dat de
baseline nul is.

**Bijdrage en efficiëntie, apart.** Die worden steeds door elkaar gehaald. Een groot kanaal is niet
per se een goed kanaal; een klein kanaal niet per se een slecht. Zeg het hardop.

**Onzekerheid, op de dia.** Een kanaal waarvan het interval een factor drie beslaat, is niet
gemeten. Dit is de waardevolste dia van het deck en de dia die het vaakst sneuvelt door tijdgebrek:
schrap hem niet. Een breed interval presenteren als puntschatting is hoe een model zes maanden later
zijn geloofwaardigheid verliest, als het getal verschuift.

**Marginaal tegenover gemiddeld, voor iedereen die over budget beslist.** Het gemiddelde rendement
beantwoordt "was dit de moeite waard": een vraag over het verleden. Het marginale rendement is wat
de volgende euro oplevert; dat is altijd lager omdat kanalen verzadigen, en het is het enige dat het
volgende budget informeert. Herverdelen op gemiddeld rendement geeft verzadigde kanalen stelselmatig
te veel geld.

**Responscurves met de huidige spend gemarkeerd, en de extrapolatie gearceerd.** Voorbij de
waargenomen spend gokt het model, en de arcering voorkomt dat een uitkomst van de optimizer als
belofte wordt gelezen.

**Wat het model je niet kan vertellen.** Samenhangende kanalen waarvan de verdeling een aanname is;
merkeffecten op lange termijn buiten de periode; spendniveaus die nooit zijn waargenomen. Het
publiek vertrouwt modellen die hun grenzen noemen en wantrouwt modellen die dat niet doen. Deze dia
koopt geloofwaardigheid voor alles wat ervoor kwam.

**De roadmap van experimenten.** Is er geen test gedraaid, dan is dit niet optioneel en geen vaag
"we moeten meer testen": breng de concrete eerste test mee, de kosten, de duur, en welke uitkomst
het advies zou veranderen.

**Een verzoek met eigenaren en datums.** Een deck dat eindigt zonder eigenaren levert een nieuw
overleg op in plaats van een besluit.

---

## 5. Grafieken

| Vraag | Grafiek | Valkuil |
|---|---|---|
| Waar komt de uitkomst vandaan? | Waterval | De baseline weglaten of te zwak benoemen |
| Welk kanaal is het grootst? | Staaf, gesorteerd op bijdrage | Alfabetisch sorteren |
| Hoe zeker zijn we? | Intervalgrafiek | Alleen het middelpunt tekenen |
| Waar houdt spend op te werken? | Responscurve, huidige spend gemarkeerd | Niet arceren voorbij de waargenomen spend |
| Voorspelt het? | Werkelijk tegenover voorspeld, buiten de trainingsdata | De fit op de trainingsdata laten zien en het validatie noemen |
| Wat moet er veranderen? | Huidig tegenover voorgesteld, gepaarde staven | Het voorstel laten zien zonder het huidige |

Elke grafiek heeft een uitgesproken boodschap nodig. Een grafiek waarvan niemand de boodschap kan
zeggen, hoort niet in het deck.

---

## 6. Bereid je voor op de vragen

Ze zijn voorspelbaar. Voorbereid zijn is het verschil tussen een besluit en een vervolgoverleg.

**"Waarom is de baseline zo groot? Waar betalen we het bureau voor?"** De baseline is het bedrijf
dat je hebt opgebouwd, geen weggegooid geld. De taak van media is het extra daarbovenop, en een extra
op een grote basis is in absolute zin nog steeds groot.

**"Welk ene getal zet ik in het plan?"** De ondergrens als het verdedigbaar moet zijn; het middelpunt
als het een prognose is die je gaat bijstellen. Zeg welke, en meng de twee nooit tussen kanalen.

**"Waarom is dit veranderd sinds het vorige model?"** Modellen worden op nieuwe data opnieuw geschat
en schattingen bewegen. Volg de marge, niet het punt: overlapt de nieuwe marge met de oude, dan is er
eigenlijk niets veranderd.

**"Dus we moeten stoppen met X?"** Op basis van alleen waarnemingsdata bijna nooit de juiste
conclusie. Stel een stap omlaag voor, gemeten, en dan nog een. Die volgorde is ook het goedkoopste
experiment dat er is.

**"Het platform zegt dat dit kanaal 8x ROAS haalt."** De ROAS van een platform is last-touch-eer
voor conversies die grotendeels toch wel waren gebeurd. De twee getallen meten iets anders, en het
verschil is meestal het grootst precies waar het kanaal het minst extra oplevert.

**"Kunnen we de hele herverdeling in één keer doen?"** Ga een deel van de weg, wacht een volledige
aankoopcyclus, vergelijk de uitkomst met wat het model voorspelde, en verplaats dan de rest.

**"Hoe zeker ben je?"** Antwoord met de echte zekerheid, ook als die laag is. Een modelleur die zegt
"niet erg, hierom, en dit is de test die het oplost" wordt veel langer vertrouwd dan een die nooit
een voorbehoud maakt.

---

## 7. Dingen die stil je geloofwaardigheid slopen

* Een puntschatting waar het interval breed was.
* De fit op de trainingsdata gepresenteerd als validatie.
* Een advies van de optimizer dat voorbij de waargenomen spend extrapoleert, zonder markering.
* Een organisch kanaal met een ROAS.
* Een kanaal met 40% van de bijdrage zonder uitleg waarom.
* Een getal dat sinds vorig kwartaal is verschoven, zonder verklaring.
* Elk spoortje van verdedigend gedrag bij kritiek. De onzekerheid *is* de bevinding; haar
  presenteren als een zwakte die je klein moet houden, roept precies de scepsis op die ze verdient.

---

## Verwante skills

`mmm-rapporteren` voor de geschreven rapporten achter de decks.
`mmm-bijdrage-en-rendement` voor bijdrage, ROAS en marginaal tegenover gemiddeld.
`mmm-budgetverdeling` voor de herverdeling zelf.
`mmm-testplanning` voor de roadmap-dia.
