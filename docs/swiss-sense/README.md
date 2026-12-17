# Onderzoek Swiss Sense: stand van zaken

*Ronde 1 afgerond op 17 december 2026. De aanpak staat in `docs/swiss-sense-onderzoeksopzet.md`.*

## In het kort

**Het beeld is helder genoeg voor de grote lijnen, maar te dun voor een realistische weekkalender.**

- **Bevestigd:**
  - Swiss Sense verkoopt vooral in de winkel. De website is voor oriëntatie en het maken van afspraken.
  - Tv is al jaren het hoofdkanaal. De campagne van mei 2023 combineerde tv met radio, online video, social en materiaal in de winkel.
  - Er zijn folders, een affiliateprogramma en PR met influencers.
  - Er geldt vrijwel altijd korting, met wisselende extra acties erbovenop, waaronder Black Friday.
  - Het bedrijf groeit: herfinanciering in 2025, nieuwe winkels eind 2025 en begin 2026, en het digitale merk Kameo Sleep.
- **Nog niet bekend:**
  - Wanneer welke digitale campagnes liepen (search, social, display).
  - Of en wanneer tv liep in 2024 tot en met 2026.
  - De actiekalender per week voor 2023 tot en met 2026.
  - Het aantal winkels in Nederland.
  - De omzet.
- **Waarom nog niet:** de bronnen die dit laten zien, zijn vanuit deze omgeving geblokkeerd. Het gaat om de advertentiebibliotheken van Meta, Google en TikTok, YouTube, Instagram, het webarchief met oude versies van de website, en de persruimte van Swiss Sense.

## De bestanden

| Bestand | Inhoud |
|---|---|
| `bronnenregister.md` | 20 bronnen die iets opleverden, en 8 die niet werkten |
| `bedrijfsprofiel.md` | Bedrijf, financiën, winkels, bedrijfsmodel, Kameo, concurrenten |
| `kanaaloverzicht.md` | 16 kanalen met bewijs en voorstel, plus een voorlopige kanaallijst voor de dataset |
| `actiekalender.md` | Wat we weten over kortingen en acties, plus een voorstel voor de kalender |
| `externe-factoren.md` | Welke echte CBS- en KNMI-reeksen we kunnen gebruiken, en wat er níet in mag |
| `aannames.md` | 17 aannames met reden en wat ze zou weerleggen |
| `ontwerp-dataset.md` | **Poort 3**: het ontwerp van de synthetische dataset, met omvang, kanalen, werkelijke effecten, ingebouwde problemen en het toetscriterium |

## Wat er nodig is voor ronde 2

De gaten zijn het snelst te dichten door **een mens met een gewone browser**. Ongeveer een half uur werk:

1. **Meta Ad Library**: zoek "Swiss Sense", land Nederland, alle advertenties. Noteer van welke datum de oudste advertentie is, hoeveel er nu actief zijn, en of het vooral om acties of om het merk gaat. Een paar schermafbeeldingen zijn genoeg.
2. **Google Ads Transparency Center**: zoek swisssense.nl, regio Nederland. Kijk welke formaten er zijn (tekst, afbeelding, video) en van wanneer.
3. **YouTube**: zoek het kanaal van Swiss Sense en noteer de commercials met hun uploaddatum. Dat geeft een benadering van de tv-golven in 2024 tot en met 2026.
4. **Wayback Machine** (web.archive.org): bekijk swisssense.nl in elke maand van 2023 tot en met 2026 en noteer de actiebanner. Dit is de belangrijkste bron voor de actiekalender.

Twee alternatieven:
- **Netwerk aanpassen**: de omgeving web.archive.org laten toestaan. Dan kan ik het webarchief zelf doorlopen. Of de verbinding werd geweigerd door de instellingen of door een storing, is niet zeker.
- **Doorgaan met aannames**: de dataset bouwen op de huidige kennis plus de aannames in `aannames.md`. De structuur is dan realistisch, maar de precieze weken van campagnes en acties zijn bedacht.

## Volgende poort

Op 17 december 2026 besloot de gebruiker door te gaan met de aannames in plaats van de geblokkeerde bronnen zelf op te zoeken. Het ontwerp van de dataset staat in `ontwerp-dataset.md`.

De naam Swiss Sense mag worden gebruikt (besloten 17-12-2026). Poort 3 (ontwerp) is akkoord. Poort 4 is uitgevoerd: de dataset staat in `data/demo/swiss_sense_synthetisch.csv`, en de audit geeft geen blokkerende fouten (zie `ontwerp-dataset.md`, paragraaf 10).

Swiss Sense is het actieve project in `mmm-workspace/`. De demo staat in `mmm-workspace-demo/`.

**Hoofdvraag (vastgesteld 17-12-2026):** hoeveel winkelomzet leveren de online activiteiten op, en welke online activiteiten het meest? De dataset is daarop aangepast: per kanaal een eigen route naar de winkel en naar online, een klantreis die echt doorwerkt, de cijfers die de platforms zelf rapporteren, en een proef met Meta. Zie `ontwerp-dataset.md`, paragraaf 11.

**Volgende stap:** `/mmm-run`, stap 2 (de intake bevestigen), met `omzet_winkel` als doel van het hoofdmodel.
