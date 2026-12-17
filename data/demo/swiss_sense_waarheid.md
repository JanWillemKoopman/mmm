# Waarheid bij de synthetische Swiss Sense-dataset

> **Dit is een synthetische oefendataset.** Er staan geen echte cijfers van Swiss Sense in. Patronen (kanalen, campagnegolven, acties, winkels) zijn losjes gebaseerd op openbare informatie (zie `docs/swiss-sense/`). Omzet, budgetten en effecten zijn bedacht.
>
> **Blinde toets:** zet de waarden uit dit bestand níet in de priors van het model. Gebruik ze alleen om achteraf te controleren of het model ze terugvindt.

Gemaakt met `scripts/genereer_swiss_sense.py`, startgetal toeval 20261217. Opnieuw draaien geeft precies dezelfde dataset.

## 1. Omvang

| Wat | Waarde |
|---|---|
| Periode | 2022-12-19 t/m de week van 2026-12-07 (208 weken) |
| Omzet per jaar (gemiddeld) | € 200,70 mln |
| Omzet 2022 (2 weken) | € 7,23 mln |
| Omzet 2023 (52 weken) | € 193,26 mln |
| Omzet 2024 (53 weken) | € 206,09 mln |
| Omzet 2025 (52 weken) | € 204,38 mln |
| Omzet 2026 (49 weken) | € 189,08 mln |
| Mediabudget per jaar (werkelijk, incl. affiliate) | € 16,09 mln |
| Aandeel van de omzet dat door media komt (verwacht) | 17,6% |
| Aandeel basis (zonder media) | 82,4% |

## 2. Werkelijk effect per kanaal

ROAS = extra omzet (incl. naijleffect) per euro **werkelijke** besteding over de hele periode. De bijdrage is de verwachte bijdrage, zonder het toeval.

| Kanaal | Besteding totaal | Werkelijke ROAS | Bijdrage totaal | Aandeel in omzet | Halfwaardetijd (weken) | Verzadiging | Slapen / beddengoed |
|---|---|---|---|---|---|---|---|
| `tv` | € 22,32 mln | **2,50** | € 55,81 mln | 7,0% | 4 | zwak | 90 / 10 |
| `radio` | € 5,10 mln | **1,80** | € 9,18 mln | 1,2% | 2 | middel | 85 / 15 |
| `online_video` | € 4,46 mln | **1,50** | € 6,70 mln | 0,8% | 3 | middel | 85 / 15 |
| `meta` | € 7,65 mln | **2,20** | € 16,84 mln | 2,1% | 1 | middel | 60 / 40 |
| `tiktok` | € 0,89 mln | **0,80** | € 0,71 mln | 0,1% | 1 | sterk | 50 / 50 |
| `search_brand` | € 1,91 mln | **0,60** | € 1,15 mln | 0,1% | 0 | sterk | 75 / 25 |
| `search_generic` | € 5,10 mln | **2,80** | € 14,29 mln | 1,8% | 1 | sterk | 60 / 40 |
| `shopping_pmax` | € 5,10 mln | **3,00** | € 15,31 mln | 1,9% | 0 | sterk | 30 / 70 |
| `display` | € 3,19 mln | **1,00** | € 3,19 mln | 0,4% | 1 | middel | 70 / 30 |
| `affiliate` | € 1,12 mln | **0,40** | € 0,45 mln | 0,1% | 0 | geen (lineair) | 40 / 60 |
| `folders` | € 5,10 mln | **2,00** | € 10,20 mln | 1,3% | 1 | middel | 70 / 30 |
| `pr_influencers` | € 1,28 mln | **1,50** | € 1,91 mln | 0,2% | 2 | middel | 60 / 40 |
| `kameo_media` | € 0,89 mln | **0,30** | € 0,27 mln | 0,0% | 1 | sterk | 70 / 30 |
| `email_sends` | geen kosten | – | € 4,75 mln | 0,6% | 0 | geen | 40 / 60 |

**Meta en de meetbreuk:** op de gerapporteerde kolom `meta` (vanaf 2024-06-03 10% te hoog) is de ROAS 2,06. Op de werkelijke besteding is hij 2,20.

### Technische parameters

Per kanaal: bijdrage(t) = beta × logistic(adstock(invoer)(t) / schaal, lam), met logistic(x, lam) = (1 − e^(−lam·x)) / (1 + e^(−lam·x)). Adstock is geometrisch en genormaliseerd (de gewichten tellen op tot 1), l_max = 12, alpha = 0,5^(1/halfwaardetijd). Schaal = het gemiddelde van de geadstockte invoer over de weken waarin die groter is dan 0. Bij tv is de invoer `tv_grp` (het bereik), niet de besteding. Affiliate is lineair: bijdrage = 0,4 × besteding.

| Kanaal | Invoer | alpha | lam | schaal | beta (€) |
|---|---|---|---|---|---|
| `tv` | `tv_grp` | 0,841 | 0,5 | 66,2 | 1.152.568 |
| `radio` | `radio` | 0,707 | 1,0 | 24.499,2 | 102.454 |
| `online_video` | `online_video` | 0,794 | 1,0 | 21.106,5 | 71.143 |
| `meta` | `meta` | 0,500 | 1,0 | 36.626,3 | 177.294 |
| `tiktok` | `tiktok` | 0,500 | 2,0 | 6.202,0 | 10.477 |
| `search_brand` | `search_brand` | 0,000 | 2,0 | 9.199,2 | 7.490 |
| `search_generic` | `search_generic` | 0,500 | 2,0 | 24.371,6 | 93.016 |
| `shopping_pmax` | `shopping_pmax` | 0,000 | 2,0 | 24.531,1 | 102.579 |
| `display` | `display` | 0,500 | 1,0 | 15.149,0 | 34.433 |
| `folders` | `folders` | 0,500 | 1,0 | 24.378,8 | 107.964 |
| `pr_influencers` | `pr_influencers` | 0,707 | 1,0 | 9.855,9 | 38.220 |
| `kameo_media` | `kameo_media` | 0,500 | 2,0 | 15.062,7 | 6.055 |
| `affiliate` | `affiliate` | 0,000 | – | – | 0 |

Email: € 12.000 omzet per 100.000 verstuurde mails, alleen in weken met een extra actie.

## 3. Acties, winkels en externe factoren

Deze werken vermenigvuldigend op de basisomzet (niet op de media-bijdrage).

| Factor | Effect |
|---|---|
| `korting_basis_pct` | +0,5% per procentpunt boven 30 |
| `extra_korting_pct` | +1,5% per procentpunt |
| `black_friday_week` | +15% bovenop de korting |
| `winkels_nl` | +1,1% per extra winkel, opbouw over 8 weken na opening |
| `consumentenvertrouwen_grote_aankopen` | +0,3% per punt t.o.v. het gemiddelde |
| `prijsindex_woninginrichting` | omzet ∝ (index / index week 1)^0,5 |
| `temperatuur_gem` | -0,4% per graad boven 20 °C |
| `feestdag_week` | -3% |
| `schoolvakantie_aandeel` | -8% × aandeel |
| `salarisweek` | +2% |
| `concurrent_mediadruk` | -0,07% per punt boven 100 |
| Trend | +2% per jaar |
| Seizoen | per maand, zie `SEIZOEN` in het script (hoog jan, mrt-apr, sep-nov; laag zomer) |

Winkelopeningen: 2025-12-08 Maastricht; 2026-01-12 Assen; 2026-01-26 Emmen; 2026-05-11 nieuwe winkel (aanname).

## 4. Bewust ingebouwde problemen

| Probleem | Waar |
|---|---|
| Tv en radio lopen samen | correlatie tussen de bestedingen 0,76 |
| Merkzoeken komt door tv | `search_brand`-kosten volgen `merkzoekopdrachten`, die stijgen met tv (correlatie tv en search_brand 0,55) |
| Affiliatekosten volgen de omzet | `affiliate` = 7% van `affiliate_omzet` (10% van de online omzet) |
| Reclame valt samen met acties | meta, display, folders, tiktok en search hoger in actieweken |
| Drukke jaarwisseling 2025-2026 | Kameo vanaf 2025-11-03, winkelopeningen dec 2025 – jan 2026 |
| Onverklaarde piek | week van 2025-06-16: omzet slapen × 1,25 (geen oorzaak in de data) |
| Meetbreuk | `meta` vanaf 2024-06-03 10% te hoog gerapporteerd (bereik ongewijzigd) |
| Ontbrekende weken | `folders` en `folders_oplage` leeg in de weken van 2024-02-12, 2024-02-19, 2024-10-07. De folders liepen wél: het effect zit in de omzet. |
| Kleine kanalen | `tiktok` (vanaf 2024-03-04) en `pr_influencers` |
| Tussenstappen | `merkzoekopdrachten`, `website_sessies`, `afspraken`, `winkelbezoek`, `affiliate_omzet`: níet als verklarende factor gebruiken |

Tv-golven (start, aantal weken): 2022-12-19 (2); 2023-01-02 (4); 2023-02-20 (5); 2023-05-08 (6); 2023-09-04 (5); 2023-11-06 (3); 2024-01-01 (4); 2024-03-04 (5); 2024-05-06 (3); 2024-09-02 (5); 2024-11-11 (3); 2024-12-30 (4); 2025-02-24 (5); 2025-05-19 (3); 2025-09-08 (5); 2025-11-10 (3); 2025-12-29 (4); 2026-03-02 (5); 2026-05-25 (3); 2026-09-21 (5); 2026-11-09 (3).

## 5. Bronnen van de echte reeksen

- CBS StatLine 83693NED, consumentenvertrouwen, 'gunstige tijd voor grote aankopen' (gecorrigeerd), per maand. December 2026 ontbrak en is gelijkgesteld aan november 2026. Licentie CC BY 4.0.
- CBS StatLine 86141NED, CPI 2025=100, categorie 051110 'Meubelen voor het huis', per maand. December 2026 idem. Licentie CC BY 4.0.
- KNMI daggegevens, station 260 De Bilt, etmaalgemiddelde temperatuur, weekgemiddelde. Licentie CC BY 4.0.
- De data van de zomervakanties per regio zijn een benadering en niet nagekeken.

