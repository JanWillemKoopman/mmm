# Waarheid bij de synthetische Swiss Sense-dataset

> **Dit is een synthetische oefendataset.** Er staan geen echte cijfers van Swiss Sense in. Patronen (kanalen, campagnegolven, acties, winkels) zijn losjes gebaseerd op openbare informatie (zie `docs/swiss-sense/`). Omzet, budgetten en effecten zijn bedacht.
>
> **Blinde toets:** zet de waarden uit dit bestand níet in de priors van het model. Gebruik ze alleen om achteraf te controleren of het model ze terugvindt. De proef in `swiss_sense_experimenten.csv` mag wél in het model: dat is een meting die Swiss Sense in het echt ook zou hebben.

Gemaakt met `scripts/genereer_swiss_sense.py`, startgetal toeval 20261217. Opnieuw draaien geeft precies dezelfde dataset.

## 1. Omvang

| Wat | Waarde |
|---|---|
| Periode | 2022-12-19 t/m de week van 2026-12-07 (208 weken) |
| Omzet per jaar (gemiddeld) | € 200,31 mln |
| waarvan winkel | € 165,28 mln (82,5%) |
| waarvan online | € 35,03 mln (17,5%) |
| Omzet 2022 (2 weken) | € 6,69 mln |
| Omzet 2023 (52 weken) | € 194,42 mln |
| Omzet 2024 (53 weken) | € 206,15 mln |
| Omzet 2025 (52 weken) | € 201,95 mln |
| Omzet 2026 (49 weken) | € 189,29 mln |
| Mediabudget per jaar (werkelijk, incl. affiliate) | € 16,04 mln |
| Aandeel van de omzet dat door media komt (verwacht) | 17,6% |
| Aandeel van de winkelomzet dat door media komt | 15,9% |
| Aandeel van de online omzet dat door media komt | 25,6% |

## 2. Hoofdvraag: wat levert elk kanaal op in de winkel en online?

ROAS = extra omzet (incl. naijleffect) per euro **werkelijke** besteding over de hele periode, zonder het toeval. *Winkel* = extra winkelomzet, *online* = extra online omzet. Online kanalen zijn alle kanalen behalve tv, radio en folders.

| Kanaal | Soort | Besteding totaal | ROAS winkel | ROAS online | **ROAS totaal** | Deel in winkel | Halfwaarde online / winkel (wk) | Verzadiging |
|---|---|---|---|---|---|---|---|---|
| `tv` | offline | € 22,32 mln | 2,20 | 0,30 | **2,50** | 88% | 2 / 4 | zwak |
| `radio` | offline | € 5,10 mln | 1,53 | 0,27 | **1,80** | 85% | 1 / 2 | middel |
| `online_video` | online | € 4,46 mln | 1,20 | 0,30 | **1,50** | 80% | 1 / 3 | middel |
| `meta` | online | € 7,61 mln | 1,54 | 0,66 | **2,20** | 70% | 0 / 2 | middel |
| `tiktok` | online | € 0,89 mln | 0,48 | 0,32 | **0,80** | 60% | 0 / 2 | sterk |
| `search_brand` | online | € 1,91 mln | 0,45 | 0,15 | **0,60** | 75% | 0 / 1 | sterk |
| `search_generic` | online | € 5,10 mln | 1,82 | 0,98 | **2,80** | 65% | 0 / 2 | sterk |
| `shopping_pmax` | online | € 5,10 mln | 1,05 | 1,95 | **3,00** | 35% | 0 / 1 | sterk |
| `display` | online | € 3,19 mln | 0,60 | 0,40 | **1,00** | 60% | 0 / 2 | middel |
| `affiliate` | online | € 0,97 mln | 0,04 | 0,36 | **0,40** | 10% | 0 / 0 | geen (lineair) |
| `folders` | offline | € 5,10 mln | 1,80 | 0,20 | **2,00** | 90% | 0 / 1 | middel |
| `pr_influencers` | online | € 1,28 mln | 1,05 | 0,45 | **1,50** | 70% | 1 / 2 | middel |
| `kameo_media` | online | € 0,89 mln | 0,18 | 0,12 | **0,30** | 60% | 0 / 1 | sterk |
| `email_sends` | online | geen kosten | – | – | – | 50% | 0 / 1 | geen |

**Samen leveren de online kanalen € 38,83 mln winkelomzet en € 26,56 mln online omzet op** (incl. email). Van elke euro die online kanalen opleveren, landt 59% in de winkel. Per euro online besteding: ROAS winkel 1,24, online 0,85.

**Meta en de meetbreuk:** op de gerapporteerde kolom `meta` (vanaf 2024-06-03 10% te hoog) is de totale ROAS 2,06. Op de werkelijke besteding is hij 2,20.

### Klantreis: online → afspraak of binnenloop → winkel

Van de winkelomzet die online kanalen opleveren, loopt 40% via een online gemaakte afspraak (gemiddeld € 900 winkelomzet per afspraak) en 60% via mensen die zonder afspraak binnenlopen. Basisafspraken: 30% van de basis-winkelomzet slapen, gedeeld door € 900. Opkomst bij een afspraak 85%; binnenlopers kopen in 30% van de bezoeken, gemiddelde bon € 1.650.

Gemiddeld per week: 810 basisafspraken en 83 extra afspraken door online media.

`afspraken`, `winkelbezoek` en `website_sessies` zijn tussenstappen: ze horen **niet** als verklarende factor in het model van de winkelomzet (dan meet je het effect van online weg). Ze zijn wel bruikbaar om achteraf te controleren of de route klopt.

### Technische parameters per route

Per kanaal en route: bijdrage(t) = beta × logistic(adstock(invoer)(t) / schaal, lam), met logistic(x, lam) = (1 − e^(−lam·x)) / (1 + e^(−lam·x)). Adstock is geometrisch en genormaliseerd (de gewichten tellen op tot 1), l_max = 12, alpha = 0,5^(1/halfwaardetijd). Schaal = het gemiddelde van de geadstockte invoer over de weken waarin die groter is dan 0. Bij tv is de invoer `tv_grp` (het bereik), niet de besteding. Affiliate is lineair. Beta is per route gekozen zodat ROAS × deel per route uitkomt.

| Kanaal | Route | Invoer | alpha | lam | schaal | beta (€) |
|---|---|---|---|---|---|---|
| `tv` | winkel | `tv_grp` | 0,841 | 0,5 | 66,2 | 1.014.260 |
| `tv` | online | `tv_grp` | 0,707 | 0,5 | 66,7 | 139.833 |
| `radio` | winkel | `radio` | 0,707 | 1,0 | 24.499,2 | 87.086 |
| `radio` | online | `radio` | 0,500 | 1,0 | 24.620,1 | 16.434 |
| `online_video` | winkel | `online_video` | 0,794 | 1,0 | 21.106,5 | 56.914 |
| `online_video` | online | `online_video` | 0,500 | 1,0 | 21.389,5 | 14.508 |
| `meta` | winkel | `meta` | 0,707 | 1,0 | 36.212,9 | 123.225 |
| `meta` | online | `meta` | 0,000 | 1,0 | 36.583,3 | 53.168 |
| `tiktok` | winkel | `tiktok` | 0,707 | 2,0 | 6.103,7 | 5.036 |
| `tiktok` | online | `tiktok` | 0,000 | 2,0 | 19.761,2 | 8.397 |
| `search_brand` | winkel | `search_brand` | 0,500 | 2,0 | 9.141,6 | 5.575 |
| `search_brand` | online | `search_brand` | 0,000 | 2,0 | 9.199,2 | 1.872 |
| `search_generic` | winkel | `search_generic` | 0,707 | 2,0 | 24.173,8 | 60.508 |
| `search_generic` | online | `search_generic` | 0,000 | 2,0 | 24.531,1 | 32.620 |
| `shopping_pmax` | winkel | `shopping_pmax` | 0,500 | 2,0 | 24.431,5 | 35.724 |
| `shopping_pmax` | online | `shopping_pmax` | 0,000 | 2,0 | 24.531,1 | 66.677 |
| `display` | winkel | `display` | 0,707 | 1,0 | 15.019,3 | 20.291 |
| `display` | online | `display` | 0,000 | 1,0 | 15.332,0 | 14.750 |
| `folders` | winkel | `folders` | 0,500 | 1,0 | 24.378,8 | 97.168 |
| `folders` | online | `folders` | 0,000 | 1,0 | 26.033,0 | 11.471 |
| `pr_influencers` | winkel | `pr_influencers` | 0,707 | 1,0 | 9.855,9 | 26.754 |
| `pr_influencers` | online | `pr_influencers` | 0,500 | 1,0 | 10.006,1 | 13.930 |
| `kameo_media` | winkel | `kameo_media` | 0,500 | 2,0 | 15.062,7 | 3.633 |
| `kameo_media` | online | `kameo_media` | 0,000 | 2,0 | 15.332,0 | 2.430 |
| `email_sends` | winkel | `email_sends` | 0,500 | – | – | – |
| `email_sends` | online | `email_sends` | 0,000 | – | – | – |
| `affiliate` | winkel | `affiliate` | 0,000 | – | – | 0,04 |
| `affiliate` | online | `affiliate` | 0,000 | – | – | 0,36 |

Email: € 12.000 omzet per 100.000 verstuurde mails, alleen in weken met een extra actie, verdeeld over winkel en online volgens de tabel.

## 2a. Wat de platforms zelf rapporteren

De kolommen `*_platform_omzet` bootsen de conversiewaarde na die Meta Ads en Google Ads zelf tonen. Ze zien alleen online aankopen, en rekenen zich ook aankopen toe die zonder de advertentie toch waren gekomen (vooral merkzoeken). **Gebruik ze niet als invoer van het model**; ze dienen om te laten zien hoe ver de platformcijfers van het echte effect af liggen.

| Kolom | Kanaal | Platform-ROAS | Werkelijke ROAS online | Werkelijke ROAS totaal |
|---|---|---|---|---|
| `meta_platform_omzet` | `meta` | 1,28 | 0,66 | 2,20 |
| `google_search_brand_platform_omzet` | `search_brand` | 17,08 | 0,15 | 0,60 |
| `google_search_generic_platform_omzet` | `search_generic` | 1,81 | 0,98 | 2,80 |
| `google_shopping_platform_omzet` | `shopping_pmax` | 3,40 | 1,95 | 3,00 |

Platform-ROAS is gerekend op de besteding zoals die in de dataset staat (bij Meta dus inclusief de meetbreuk).

## 2b. De proef met Meta (geo-holdout)

Van 2025-04-07 tot en met de week van 2025-05-12 (6 weken) stond Meta uit in 20% van de regio's. De landelijke Meta-besteding was in die weken 20% lager; dat zit al in de kolom `meta`. De omzet is gemeten over de testweken plus 4 naweken (voor het naijleffect).

| Uitkomst | Werkelijk verschil (hele venster) | Per testweek | Gemeten per testweek (in csv) | Standaardfout |
|---|---|---|---|---|
| `omzet_winkel` | € 53.392 | € 8.899 | € 10.474 | € 2.225 |
| `omzet_online` | € 25.728 | € 4.288 | € 5.047 | € 1.072 |
| `omzet` | € 79.121 | € 13.187 | € 15.522 | € 3.297 |

Ingehouden Meta-besteding: gemiddeld € 8.137 per testweek (in de eenheden van de kolom `meta`), bij een besteding van € 32.548 per week tijdens de test.

De gemeten waarde heeft één meetfout (dezelfde voor alle drie de uitkomsten), net als bij een echte proef.

## 3. Acties, winkels en externe factoren

Deze werken vermenigvuldigend op de basisomzet (niet op de media-bijdrage), in de winkel en online gelijk.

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
| Platformcijfers | `*_platform_omzet` overschatten het online effect en missen de winkel |
| Proef in de data | `meta` 20% lager van 2025-04-07 t/m 2025-05-12 |

Tv-golven (start, aantal weken): 2022-12-19 (2); 2023-01-02 (4); 2023-02-20 (5); 2023-05-08 (6); 2023-09-04 (5); 2023-11-06 (3); 2024-01-01 (4); 2024-03-04 (5); 2024-05-06 (3); 2024-09-02 (5); 2024-11-11 (3); 2024-12-30 (4); 2025-02-24 (5); 2025-05-19 (3); 2025-09-08 (5); 2025-11-10 (3); 2025-12-29 (4); 2026-03-02 (5); 2026-05-25 (3); 2026-09-21 (5); 2026-11-09 (3).

## 5. Bronnen van de echte reeksen

- CBS StatLine 83693NED, consumentenvertrouwen, 'gunstige tijd voor grote aankopen' (gecorrigeerd), per maand. December 2026 ontbrak en is gelijkgesteld aan november 2026. Licentie CC BY 4.0.
- CBS StatLine 86141NED, CPI 2025=100, categorie 051110 'Meubelen voor het huis', per maand. December 2026 idem. Licentie CC BY 4.0.
- KNMI daggegevens, station 260 De Bilt, etmaalgemiddelde temperatuur, weekgemiddelde. Licentie CC BY 4.0.
- De data van de zomervakanties per regio zijn een benadering en niet nagekeken.

