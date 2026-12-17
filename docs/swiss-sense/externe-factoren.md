# Externe factoren voor Swiss Sense (Nederland)

*Ronde 1, 17 december 2026. De codes [B1] enzovoort verwijzen naar `bronnenregister.md`.*

## Conclusie

Voor de belangrijkste externe factoren bestaan **openbare echte reeksen** van het CBS en het KNMI, en voor de feestdagen een vaste kalender.
Voorstel: gebruik waar het kan de **echte reeksen** voor 2023 tot en met 2026 als externe factor in de synthetische data. Dan staan er echte schommelingen in, zoals het dieptepunt van het consumentenvertrouwen in het voorjaar van 2026, en niet alleen bedachte.
Het downloaden en omzetten van die reeksen gebeurt bij poort 4, want daar is code voor nodig.

| Factor | Echte reeks beschikbaar? | Bron | Voorstel | Waarom het ertoe doet |
|---|---|---|---|---|
| **Consumentenvertrouwen**, vooral "gunstige tijd voor grote aankopen" | Ja, per maand | CBS-tabel 83693NED [B18] | Echte reeks, omgezet naar weken | Een bed is een grote aankoop. In 2026 zakte dit naar −44 (april) en −46 (mei) en herstelde daarna tot −33 (november) [B18]. Dat geeft een echte schommeling die het model moet kunnen scheiden van de reclame. |
| **Omzet van winkels in meubels en woninginrichting** | Ja, per maand (index) | CBS-tabel 85828NED [B19] | Als **controle** van het seizoenspatroon van de synthetische omzet, niet als invoer | Het laat het echte seizoenspatroon van de woonbranche zien. Als invoer zou het de omzet van Swiss Sense zelf deels bevatten, en dan verklaar je de omzet met zichzelf. |
| **Woningverkopen en verhuizingen** | Waarschijnlijk, per maand (Kadaster en CBS) | Nog niet gevonden | Echte reeks als die er is, anders een aanname | Wie verhuist, koopt vaak een nieuw bed |
| **Feestdagen** | Ja, vaste kalender | Rijksoverheid | Vlaggen per week: Pasen, Koningsdag, Hemelvaart, Pinksteren, kerst, oud en nieuw | In weken met feestdagen zijn er minder of juist meer winkelbezoekers |
| **Schoolvakanties** | Ja, per regio | Rijksoverheid | Een vlag per week (een deel van het land heeft vakantie) | In de zomer is het rustig in woonwinkels |
| **Black Friday** | Ja, kalender | – | Een vlag per week | Een scherpe piek die anders bij de reclame terechtkomt |
| **Salarisweek** | Ja, kalender | – | Een vlag voor de week waarin de 25e valt | Een mogelijke kleine piek, te toetsen |
| **Weer** | Ja, per dag | KNMI | Gemiddelde temperatuur per week | Warme weken: minder winkelbezoek (aanname, te toetsen) |
| **Aantal winkels in NL** | Nee, niet openbaar per week | [B5][B6][B7] | Synthetische reeks met stappen bij de bekende openingen (eind 2025, begin 2026) | Meer winkels betekent meer omzet zonder extra reclame |
| **Concurrentie** | Nee | – | Een synthetische index van de mediadruk van concurrenten, met golven | Hun campagnes trekken klanten weg. In de echte praktijk is dit vaak alleen te koop bij gespecialiseerde bureaus. |
| **Prijsniveau / inflatie** | Ja, per maand | CBS (consumentenprijsindex, woninginrichting) | Echte reeks | Prijsverhogingen veranderen de omzet zonder dat er meer bedden worden verkocht |

## Wat niet als verklarende factor in het model mag (mediators)

Dit zijn tussenstappen waarlangs reclame werkt:
- websitebezoek;
- adviesafspraken;
- winkelbezoek;
- het aantal zoekopdrachten op de merknaam.

In de synthetische data maken we ze wel aan, omdat het winkelmodel (eerst online oriënteren, dan in de winkel kopen) precies zo werkt. In het model gebruiken we ze alleen om te controleren of het model klopt, niet om de omzet te verklaren. Zet je ze er wel in, dan meet je het effect van de reclame weg.
