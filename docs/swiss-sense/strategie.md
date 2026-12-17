# De strategie van Swiss Sense en wat die betekent voor het mediamodel

*Onderzocht op 17 december 2026, als voorbereiding op de intake (stap 2 van `/mmm-run`). De bronnen staan onderaan, met nummers die doorlopen vanaf `bronnenregister.md`.*

## Conclusie

**Swiss Sense wil de "slaapexpert" zijn die online inspireert en in de winkel verkoopt. Tegelijk investeert het fors in digitaal: data, persoonlijke e-mails en het nieuwe online merk Kameo.** Voor het mediamodel betekent dit dat de vraag "wat levert online op in de winkel?" geen bijzaak is. Het is precies de vraag waarop de digitale investeringen moeten worden verantwoord. Online campagnes zijn bedoeld om mensen naar een afspraak of de winkel te krijgen. Platformcijfers zien dat effect niet. Daarom is het model op de winkelomzet het hoofdmodel.

## Wat we weten (bevestigd)

| # | Bevinding | Bron |
|---|---|---|
| 1 | Familiebedrijf, opgericht in 1918 in Uden, in de vierde generatie (ceo Martin Diks). Gebruikt "Al meer dan 100 jaar dé beddenmakers" als hoofdboodschap. | B21, B23 |
| 2 | **Positionering als slaapexpert**: gratis persoonlijk slaapadvies, "Slaapadvies met 100% tevredenheidsgarantie", 90 nachten proefslapen en 25 jaar garantie op frame- en veerbreuk. | B21 |
| 3 | **De afspraak staat centraal**: "Maak een afspraak en ontvang gratis persoonlijk advies op een moment dat jou uitkomt." Er is ook extra korting voor wie een afspraak maakt (eerder gevonden, B9). | B21 |
| 4 | **Permanente acties**: "tot 50% korting" op boxsprings, "1+1 gratis" op kussens, "20% korting" op dekbedden, en "tot € 750 éxtra korting" op snel leverbare boxsprings. | B21 |
| 5 | Ruim 120 winkels in vijf landen (NL, BE, DK, DE, AT). De site noemt elders ook "meer dan 100" en "125"; die getallen spreken elkaar tegen. Ongeveer 1.050 medewerkers. | B21, B22 |
| 6 | **Herfinanciering van ruim € 100 miljoen (juli 2025)** om "internationale groei te versnellen en meer te investeren in digitalisering". | B24 |
| 7 | **Digitaal en data**: één klantprofiel uit online, winkel, app en loyaliteit (platform Insider One). E-mail, sms, WhatsApp en push worden persoonlijk gemaakt. De helft van de actieve klanten krijgt wekelijks een persoonlijke nieuwsbrief. Het doel is advies in de winkel en online contact aan elkaar te koppelen. Dit is een eigen verhaal van de leverancier, gericht op Duitsland en Oostenrijk. | B23 |
| 8 | **Kameo Sleep**: een online merk dat in november 2025 zacht werd gelanceerd. Modulaire producten zoals de verstelbare Kameo Flex-matras. De producten zijn ook in de Swiss Sense-winkels te zien en te bestellen. Het merk richt zich op snelle internationale groei. | B22 |
| 9 | Prijs "Beste Winkelketen van Nederland 2026-2027", categorie Slapen. | B21 |
| 10 | Toon: warm, persoonlijk en met "je". Bijvoorbeeld "Jouw beste slaap ooit. Beloofd." en "Yoohoo… tijd om te gaan proefliggen!" | B21 |

## Wat we daaruit afleiden voor het model (afgeleid)

- **De rol van online is de klant naar de winkel brengen.** Platformcijfers meten alleen online aankopen. Bij een bedrijf dat vooral in de winkel verkoopt, laten ze dus het grootste deel van de waarde van online campagnes buiten beeld. Dit onderbouwt de hoofdvraag uit stap 0.
- **E-mail is een eigen kanaal zonder mediakosten** en wordt steeds persoonlijker. In het model telt e-mail daarom mee als *organic media*: het effect wordt gemeten, maar er is geen ROAS (opbrengst per euro).
- **Acties lopen bijna altijd.** Korting is geen campagne maar de vaste achtergrond. In het model is korting daarom een controlevariabele (pricing), geen kanaal.
- **Kameo en de nieuwe winkels starten in dezelfde maanden** (eind 2025 en begin 2026). Het model kan die twee effecten slecht uit elkaar halen; dat vond de audit ook. In het rapport behandelen we Kameo daarom met extra voorzichtigheid.
- **Internationale groei en digitale investeringen** maken de budgetbeslissing voor 2027 belangrijk. Het geld voor digitaal moet zich bewijzen, en tv is het grootste en meest vanzelfsprekende alternatief.

## Wat we níet weten (en dus aannemen in de intake)

Omzet, mediabudgetten, het aandeel online en de huidige verdeling over de kanalen zijn niet openbaar. Die staan als aanname in `aannames.md` (A10 tot en met A17) en in de intake (`mmm-workspace/intake.md`).

## Huisstijl

De website blokkeert geautomatiseerd ophalen (Cloudflare). De gebruiker heeft daarom op 17-12-2026 zelf de CSS van swisssense.nl en een schermafbeelding van de pagina "Over Swiss Sense" aangeleverd. Daaruit komen de vaste elementen van het rapport:

| Element | Waarde | Waar in de CSS |
|---|---|---|
| Lettertype | Raleway | `@font-face` en `--font-body` |
| Hoofdkleur (knoppen, accenten) | rood `#E30414` (hover `#E72A37`) | `.button-primary` |
| Tekst en donkere vlakken | antraciet `#1C2125` (ook `#33373B`) | `.button-secondary-primary`, tekstkleur |
| Lichte achtergrond | grijs `#F2F2F1`, randen `#E4E4E4` | `.dropdown-item:hover`, `.input` |
| Afronding | 4 px | `border-radius: .25rem` |

Van de schermafbeelding komen de warme beige vlakken en de rustige, witte opbouw met vette koppen. Het rapport gebruikt **geen logo** van Swiss Sense: het merk staat alleen als tekst op de omslag. Elke pagina vermeldt dat het om synthetische oefendata gaat. Het lettertype komt uit het npm-pakket `@fontsource-variable/raleway` (SIL Open Font License, zie `docs/swiss-sense/rapport/fonts/OFL.txt`).

## Bronnen

| # | Bron | Geraadpleegd | Betrouwbaarheid |
|---|---|---|---|
| B21 | [swisssense.nl](https://www.swisssense.nl/) en [over Swiss Sense](https://www.swisssense.nl/over-swiss-sense) | 17-12-2026 | Eigen communicatie van het bedrijf; bevestigd voor wat ze zelf zeggen |
| B22 | [RetailDetail BE: Swiss Sense koestert Europese ambities met digitaal merk Kameo](https://www.retaildetail.be/nl/news/wonen/swiss-sense-koestert-europese-ambities-met-digitaal-merk-kameo/) (18-12-2025) | 17-12-2026 | Vakpers op basis van een persbericht |
| B23 | [Insider One: How Swiss Sense transformed their digital customer journey](https://insiderone.com/news/unlocking-growth-with-customer-engagement-how-swiss-sense-transformed-their-digital-customer-journey-with-insider/) (24-09-2025) | 17-12-2026 | Verhaal van de leverancier; de resultaten zijn niet onafhankelijk |
| B24 | [RetailDetail EU: Swiss Sense raises 100 million euros](https://www.retaildetail.eu/news/home/swiss-sense-raises-100-million-euros/) (01-07-2025) | 17-12-2026 | Vakpers; deels achter betaalmuur |
| – | topofminds.com (bedrijfsprofiel) | 17-12-2026 | Niet gelezen: de pagina verwijst eindeloos door naar zichzelf |
| – | Broncode van swisssense.nl (kleuren en lettertypes) | 17-12-2026 | Niet gelezen: geblokkeerd door Cloudflare |
