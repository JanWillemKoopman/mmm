---
name: mmm-regie
description: |
  Een volledig MMM-project van begin tot eind leiden: de fases, de poorten ertussen, welke specialist (sub-agent) welke fase doet, en wat waar moet zijn voordat een fase begint. Gebruik bij het draaien van een heel project, bij de vraag "wat doen we nu", als een fase klaar is en de volgende moet beginnen, of bij de keuze om werk aan een sub-agent te geven of zelf te doen.
---

# Regie over een MMM-project

De pipeline loopt: verkennen → intake → dataset → specificatie → onderzoek → model → diagnose →
validatie → uitleg → experimenten → opleveren. Elke fase heeft een **poort**: een voorwaarde die
moet gelden voordat de volgende fase iets betekent.

Daar draait het om. Een model dat is gefit voordat de dataset was afgestemd, levert een getal op
waar iemand naar gaat handelen, en dat het getal niets betekent, zie je niet aan de uitvoer.

---

## De pipeline

| # | Fase | Eigenaar | Poort vóór de volgende fase |
|---|---|---|---|
| 0 | De beslissing kaderen | jij | Er is een beslissing genoemd, met een datum en een gevolg |
| 1 | De ruwe data verkennen | `mmm-databouwer` | Elke blokkerende vraag is beantwoord door de gebruiker |
| 2 | Intake en spec | jij | Rollen per kolom afgestemd; target en eenheden afgestemd |
| 3 | De dataset bouwen | `mmm-databouwer` | Kanaalindeling ≥99% van de spend; afgestemd met finance en goedgekeurd |
| 4 | Audit en verbeterplan | `mmm-databouwer` | Geen blokkerende fouten; oordeel bekend en geaccepteerd; kritieke tips opgelost of geaccepteerd |
| 5 | Onderzoek | `mmm-onderzoeker` | Bevindingen met bron, met benoemde sterkte |
| 6 | Oorzaak en gevolg vastleggen | jij | De rol van elke variabele onderbouwd; geen mediators als controls |
| 7 | Priors en prior predictive | `mmm-modelbouwer` | Gesimuleerde uitkomsten zijn fysiek mogelijk |
| 8 | Fitten (een of meer frameworks) | `mmm-modelbouwer` | Sampler klaar; `results.json` per framework |
| 9 | Diagnose | `mmm-controleur` | Convergence schoon; baseline gezond |
| 10 | Valideren en vergelijken | `mmm-controleur` | Uitkomsten buiten de trainingsdata liggen er; onenigheid tussen frameworks benoemd |
| 11 | Verbeteren | `mmm-verbeteraar` | De score stijgt niet meer, of het budget voor rondes is op |
| 12 | Uitleggen en budgetscenario's | jij | Bijdragen met intervallen; ladder van vangrails gepresenteerd met een onderbouwd advies |
| 13 | Roadmap van experimenten | `mmm-testontwerper` | Minstens één haalbare test met genoeg power |
| 14 | Opleveren | `mmm-rapporteur` | Rapporten en decks per doelgroep; verzoeken hebben een eigenaar |

---

## De poorten die het meest tellen

**Poort 1 → 2. De blokkerende vragen uit het verkennen zijn beantwoord.** Het zijn er meestal tien
tot vijftien, en ze zijn niet af te leiden: welke kolom de target is en of die bruto of netto is,
welke variabelen media zijn en welke bedrijfshefbomen, of de datum de uitzending of de factuur is,
wat dubbele rijen betekenen, of een kanaal ooit is getest. Gokken op een van deze levert een model
op dat fout is op een manier die geen diagnose opmerkt.

**Poort 3 → 4. De spend sluit aan op het grootboek en iemand heeft het goedgekeurd.** Vóór het
bouwen van het model, niet pas bij het presenteren van de uitkomsten. Een model met mediabedragen
die finance niet herkent, overleeft de eerste review niet, en terecht.

**Poort 6 → 7. De rol van elke variabele is onderbouwd.** Een prijsindex gemodelleerd als media,
een e-mailprogramma met een ROAS, brand search die de eer krijgt voor vraag die tv maakte: dat zijn
categoriefouten, en geen diagnose vangt ze. Deze poort is een gesprek, geen controle.

**Poort 9 → 10. De convergence is schoon en de baseline gezond.** In die volgorde. Divergences en
een hoge r-hat in een MMM zijn meestal identificatieproblemen, geen kwestie van sampler-instellingen,
en een negatieve of uitgehongerde baseline maakt elk kanaalgetal daarna fout. Stop bij de eerste
fout en zeg waarom de rest nog niet te lezen is.

**Poort 12 → 14. De onzekerheid reist met elk getal mee.** Een bijdrage zonder interval is geen
bevinding, en staat een puntschatting eenmaal op een dia, dan krijg je het interval er heel moeilijk
weer bij.

---

## Uitbesteden: wanneer wel en wanneer niet

**Besteed uit** wat lang duurt, veel bestanden raakt en een duidelijk product heeft: een map exports
in kaart brengen, een fit draaien, een toernooi scoren, vier decks maken. Dat vult een
contextvenster met tussenuitvoer die niemand hoeft te bewaren.

**Doe zelf** alles wat gesprek, oordeel of kort werk is: een uitkomst uitleggen, een vraag
beantwoorden, een stukje code beoordelen, de rol van een kanaal bepalen, kiezen tussen twee
modelopbouwen. Een sub-agent begint koud en zou de context nodig hebben die jij al hebt.

**Elke opdracht aan een sub-agent moet op zichzelf staan**: sub-agents delen je gesprek niet. Geef
de absolute paden om te lezen en te schrijven, de al genomen beslissingen en door wie, de vragen die
de gebruiker al heeft beantwoord zodat de agent ze niet opnieuw stelt, en wat hij moet opleveren.

**Laat een sub-agent nooit een onduidelijkheid oplossen die bij de gebruiker hoort.** Geef de
opdracht te stoppen en de vraag te melden. Leg de vraag zelf aan de gebruiker voor. Een gok die via
een uitbestede taak de pipeline in komt, is later het moeilijkst te vinden.

**Het onafhankelijke tegelijk, het afhankelijke na elkaar.** Vier decks in één bericht; het
verkennen van twee data-aanleveringen in één bericht. Maar niets wordt gemodelleerd voordat de
dataset is afgestemd, en niets wordt gerapporteerd voordat de diagnose er is.

**Controleer wat terugkomt.** Lees het bestand, kijk of het antwoord geeft op je vraag, en kijk of
de sub-agent niet stil iets heeft beslist dat hij moest melden.

---

## Als een fase mislukt

Mislukken is normaal, en teruggaan is de juiste reactie. Wat niet kan: doorgaan en de fout in een
voetnoot zetten.

| Fout | Terug naar |
|---|---|
| De audit blokkeert op datakwaliteit | Fase 1 of 3: het is een dataprobleem, geen modelprobleem |
| De prior predictive geeft onmogelijke uitkomsten | Fase 7, daarna 6 als de opbouw de oorzaak is |
| Divergences, hoge r-hat | Fase 6: identificeerbaarheid, geen sampler-instellingen |
| Negatieve of uitgehongerde baseline | Fase 6: meestal een ontbrekende control of een opgenomen mediator |
| Fit goed, voorspelt slecht op nieuwe data | Fase 6: overfit, meestal te veel samenhangende kanalen |
| Een kanaal krijgt een onaannemelijk aandeel | Fase 6: collinearity; groepeer de kanalen en meld één eerlijk getal |
| De posterior is nauwelijks verschoven van de prior | Fase 13: de data kan dit niet beantwoorden; alleen een experiment kan dat |

Die laatste rij wordt het vaakst overgeslagen. Een parameter die door de prior wordt bepaald,
gepresenteerd als bevinding, is verzonnen, hoe goed het model verder ook is.

---

## Het geheel draaien

`/mmm-starten` is het ene startpunt. Elke sessie **scant** het het project (`project_scan.py scan`:
greenfield of brownfield, omgeving, data, bestaande modellen, status per fase, verouderde uitvoer),
**vat samen** wat het vond, **vraagt** wat alleen de gebruiker kan beantwoorden, **voert** de
volgende fase **uit**, en **legt** de beslissing bij de poort **vast** in
`mmm-workspace/progress.json` (`project_scan.py record`), zodat de volgende sessie daar verder gaat.
Een vastgelegde poort gaat weer open als verouderd als zijn invoer verandert.

Het is bewust te onderbreken: de meeste poorten zijn gesprekken, en een pipeline die zonder stoppen
tot het eind loopt, heeft vrijwel zeker ergens gegokt.

**Meld de voortgang per poort, niet per taak.** "Geblokkeerd bij poort 3: 4% van de spend is niet
ingedeeld, hier zijn de campagnenamen" is nuttig. "Bezig met datavoorbereiding" niet.

---

## Waar de tijd echt heen gaat

| Fase | Deel van het werk |
|---|---|
| Verkennen, dataset, audit (1-4) | 60-80% |
| Specificatie en priors (6-7) | 10% |
| Fitten (8) | 5% |
| Diagnose, validatie, verbeteren (9-11) | 10% |
| Uitleggen en opleveren (12-14) | 10% |

Kost het modelleren de meeste tijd, dan is de datafase overgeslagen in plaats van afgerond, en wordt
het model bijgesteld om te compenseren voor een dataset waarover niemand het eens werd.

---

## Verwante skills

`mmm-projectplan` voor planning, omgang met stakeholders en hoe vaak je ververst.
`mmm-ruwe-data` voor fase 1 en 3.
`mmm-intakevragen` voor fase 2.
`mmm-nieuw-of-bestaand` voor de keuze tussen nieuw bouwen en een bestaand model verbeteren.
