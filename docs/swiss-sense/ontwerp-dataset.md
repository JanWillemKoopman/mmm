# Ontwerp synthetische dataset Swiss Sense (Nederland)

*Poort 3, voorstel van 17 december 2026. Gebaseerd op ronde 1 van het onderzoek, aangevuld met aannames (besluit gebruiker 17-12-2026: "ga door met de aannames").
Er is nog geen code geschreven en geen data gemaakt. Dat gebeurt pas bij poort 4, na akkoord op dit ontwerp.*

## In het kort

- **208 weken**: van de week van maandag 19 december 2022 tot en met de week van maandag 7 december 2026, de laatste volle week.
- **Doel**: de omzet van Swiss Sense in Nederland, op orderdatum, winkel en online samen, opgesplitst in *slapen* en *beddengoed*.
- **12 kanalen met kosten en 1 zonder kosten**. Daarnaast acties, winkels, echte CBS- en KNMI-reeksen, en tussenstappen (website, afspraken, winkelbezoek) die alleen als controle dienen.
- **De werkelijke effecten liggen vast in dit ontwerp.** Zo kunnen we straks toetsen of het model ze terugvindt. Deze waarden gaan bewust niet in de priors (de vooraf gekozen verwachtingen van het model), net als bij de huidige demodata.
- **Bewust ingebouwde problemen**: kanalen die samen bewegen, merkzoeken dat door tv komt, affiliatekosten die de omzet volgen, en een drukke jaarwisseling 2025-2026.

**Alle getallen in dit document zijn aannames voor een oefendataset.** Het zijn geen cijfers van Swiss Sense.

---

## 1. Omvang: omzet en mediabudget

| Wat | Gekozen waarde | Hoe gekozen (aanname) |
|---|---|---|
| **Omzet in Nederland** | Gemiddeld **€ 200 miljoen per jaar**, dus ongeveer € 3,8 miljoen per week | De groep meldt een EBITDA van ruim € 55 miljoen [B6]. Bij een veronderstelde EBITDA-marge van 15 à 20% (IFRS, inclusief huur) hoort daar een groepsomzet van ongeveer € 275 tot € 365 miljoen bij. Nederland is de grootste markt; bij een aandeel van ongeveer 60% kom je rond de € 200 miljoen. Ter vergelijking: concurrent Beter Bed had in 2022 een omzet van € 229 miljoen [B20]. |
| **Verdeling slapen / beddengoed** | 85% slapen, 15% beddengoed | Boxsprings en matrassen zijn veel duurder dan kussens en dekbedden (paragraaf 1.2 van de opzet) |
| **Verdeling winkel / online** | Slapen 85% winkel, beddengoed 55% winkel. Totaal ongeveer 80% winkel. | Aanname A1 |
| **Mediabudget** | **8% van de omzet**: ongeveer € 16 miljoen per jaar | Woonwinkels die veel adverteren zitten doorgaans tussen 5 en 10% (aanname, niet gecontroleerd) |
| **Groei** | Ongeveer +2% per jaar, plus de extra winkels eind 2025 en begin 2026 | Het bedrijf groeit en is winstgevend [B6] |
| **Toeval (ruis)** | Ongeveer 5% per week | Echte omzetcijfers schommelen meer dan de huidige demodata. Daar haalt het model 1 à 2% voorspelfout, wat onrealistisch netjes is. |

## 2. Kanalen: budget, patroon en werkelijk effect

De **ROAS** is de omzet die een euro aan reclame extra oplevert, inclusief het naijleffect in de weken erna. Het gaat om de werkelijke, extra omzet (incrementeel): de omzet die er zonder die reclame niet was geweest.
Het **naijleffect** (adstock) zegt hoe lang reclame doorwerkt. "Halfwaardetijd 3 weken" betekent: na 3 weken is nog de helft van het effect over.
**Verzadiging** (saturation) zegt hoe snel extra geld minder oplevert. Bij "sterk" levert een extra euro in een drukke week al veel minder op dan in een rustige week.

| Kanaal (kolom) | Budget per jaar | Aandeel | Patroon | Werkelijke ROAS | Naijleffect (halfwaardetijd) | Verzadiging | Effect op slapen / beddengoed |
|---|---|---|---|---|---|---|---|
| `tv` (+ `tv_grp`) | € 5,6 mln | 35% | 5 golven per jaar van 3 à 6 weken, plus Black Friday | **2,5** | 4 weken | Zwak (landelijke tv raakt zelden uitgeput) | 90 / 10 |
| `radio` | € 1,3 mln | 8% | 80% in dezelfde weken als tv, plus losse golven bij acties | **1,8** | 2 weken | Middel | 85 / 15 |
| `online_video` | € 1,1 mln | 7% | Vooral in de tv-weken, met een laag niveau ertussen | **1,5** | 3 weken | Middel | 85 / 15 |
| `meta` | € 1,9 mln | 12% | Altijd aan, pieken bij acties | **2,2** | 1 week | Middel | 60 / 40 |
| `tiktok` | € 0,3 mln | 2% | Vanaf voorjaar 2024, in golven | **0,8** | 1 week | Sterk | 50 / 50 |
| `search_brand` | € 0,5 mln | 3% | Altijd aan, kosten volgen het merkzoeken | **0,6** (de meeste klikken waren er ook zonder advertentie gekomen) | 0 weken | Sterk | 75 / 25 |
| `search_generic` | € 1,3 mln | 8% | Altijd aan, seizoenspatroon | **2,8** | 1 week | Sterk | 60 / 40 |
| `shopping_pmax` | € 1,3 mln | 8% | Altijd aan | **3,0** | 0 weken | Sterk | 30 / 70 |
| `display` | € 0,8 mln | 5% | Golven rond acties | **1,0** | 1 week | Middel | 70 / 30 |
| `affiliate` | ongeveer € 0,3 mln | 2% | Kosten = 7% commissie op de affiliate-omzet (zie paragraaf 4) | **0,4** (veel van die klanten kwamen toch al) | 0 weken | n.v.t. | 40 / 60 |
| `folders` | € 1,3 mln | 8% | Vrijwel wekelijks, pieken bij grote acties, enkele weken zonder folder | **2,0** | 1 week | Middel | 70 / 30 |
| `pr_influencers` | € 0,3 mln | 2% | Losse acties, 3 à 4 per jaar | **1,5** | 2 weken | Middel | 60 / 40 |
| `email_sends` | geen kosten | – | Wekelijks, extra mails bij acties | (geen ROAS) Effect per 100.000 verstuurde mails, alleen bij acties | 0 weken | – | 40 / 60 |
| `kameo_media` | vanaf november 2025, € 0,8 mln op jaarbasis | (los) | Altijd aan, online | **0,3** op Swiss Sense (een klein overloopeffect, omdat Kameo ook in de winkels ligt) | 1 week | Sterk | 70 / 30 |

**Wat de reclame samen oplevert:** zo'n € 35 miljoen per jaar, ongeveer 18% van de omzet. De overige 82% is de *basis*: omzet die er ook zonder reclame zou zijn geweest, door merkbekendheid, winkels, seizoen en acties.
Dat aandeel is bewust realistisch. De vergelijking van modellen op de huidige demodata waarschuwde dat meer dan 80% van de omzet aan media toeschrijven zelden geloofwaardig is (`mmm-workspace/comparison/comparison.md`).

**Waarom deze ROAS-waarden?** Ze volgen de gangbare volgorde voor woonwinkels: zoeken en Shopping dichtbij de aankoop en dus hoog, tv middel met een lang effect, display en TikTok laag.
Merkzoeken en affiliate zijn bewust laag gezet: daar ziet het in de platforms van Google en het affiliatenetwerk er heel goed uit, terwijl het werkelijke extra effect klein is. Dat is een klassieke valkuil die het model moet doorzien.

## 3. Acties, winkels en externe factoren

| Kolom | Inhoud | Werkelijk effect op de omzet | Bron |
|---|---|---|---|
| `korting_basis_pct` | Vaste korting, schommelt tussen 30 en 50% | +0,5% omzet per procentpunt boven 30% | Aanname A5 |
| `extra_actie` | Naam van de extra actie in die week: januarisale, voorjaar, zomer, najaar, Black Friday, eindejaar, koopavond of geen | Zie de volgende rij | `actiekalender.md` |
| `extra_korting_pct` | Hoe diep de extra korting is (0 tot 20%) | +1,5% omzet per procentpunt, en Black Friday nog eens +15% bovenop | Aanname |
| `winkels_nl` | Aantal open winkels in Nederland: 70 aan het begin, stappen naar 73 (december 2025 en januari 2026: Maastricht, Assen, Emmen) en 74 in 2026 | +1,1% omzet per winkel, opbouwend over 8 weken na de opening | Openingen [B7], aantallen aanname A9 |
| `consumentenvertrouwen_grote_aankopen` | **Echte** CBS-reeks (83693NED), van maand naar week omgezet | +0,3% omzet per punt | CBS [B18] |
| `prijsindex_woninginrichting` | **Echte** CBS-reeks (consumentenprijsindex), van maand naar week | Hogere prijzen: hogere omzet per order, iets minder orders | CBS |
| `temperatuur_gem` | **Echte** KNMI-reeks (De Bilt), weekgemiddelde | −0,4% omzet per graad boven 20 °C | KNMI, effect aanname |
| `feestdag_week`, `schoolvakantie_aandeel`, `black_friday_week`, `salarisweek` | Kalendervlaggen | Per vlag een eigen effect (bijvoorbeeld zomervakantie −8%) | Kalender |
| `concurrent_mediadruk` | Synthetische index met golven (Beter Bed, Auping en anderen) | −2% omzet bij een hoge index | Aanname |
| `kameo_live` | 0 tot november 2025, daarna 1 | Zie `kameo_media` | [B5] |

**Seizoen**: hoog in januari (sale), maart en april, en september tot en met november. Laag in juni tot en met augustus en in de weken vlak voor kerst. Dit volgt het gangbare patroon van woonwinkels (aanname). Bij poort 4 controleren we het tegen de echte CBS-omzetindex van woonwinkels [B19].

## 4. De klantreis: tussenstappen die meegemaakt worden

Zo werkt het winkelmodel: reclame → website → afspraak → winkelbezoek → aankoop. De tussenstappen maken we mee. Ze staan in de dataset, maar **mogen niet als verklarende factor in het model** (het zijn mediators).

| Kolom | Hoe opgebouwd |
|---|---|
| `merkzoekopdrachten` | Basisniveau + tv + acties + toeval. De kosten van `search_brand` volgen deze reeks. |
| `website_sessies` | Basis + alle online kanalen + merkzoekopdrachten |
| `afspraken` | Een vast deel van de website-sessies, hoger bij acties met korting voor een winkelafspraak |
| `winkelbezoek` | Afspraken + losse binnenlopers, afhankelijk van winkels, seizoen en weer |
| `omzet_online`, `omzet_winkel` | De omzet gesplitst per verkoopkanaal |
| `affiliate_omzet` | Ongeveer 10% van de online omzet. De kosten van `affiliate` zijn 7% hiervan. Hogere omzet geeft dus hogere kosten, en niet andersom. |

## 5. Bewust ingebouwde problemen

Een te schone dataset leert ons niets. Dit zit er bewust in, met wat we van het model verwachten:

| Probleem | Hoe | Wat het model zou moeten laten zien |
|---|---|---|
| **Tv en radio lopen samen** | 80% van de radioweken valt in tv-weken. De samenhang tussen beide is ongeveer 0,8. | Brede intervallen voor radio. Mogelijk moeten ze worden samengevoegd. |
| **Reclame en acties vallen samen** | Display, meta en folders gaan omhoog in actieweken | Zonder de actiekolommen krijgt de reclame te veel eer. Met die kolommen hoort het weer te kloppen. |
| **Merkzoeken komt door tv** | `search_brand` volgt `merkzoekopdrachten`, en die volgen tv | Een te hoge ROAS voor merkzoeken als het model dit niet doorziet. Een goede toets. |
| **Affiliatekosten volgen de omzet** | Zie paragraaf 4 | Een te hoge ROAS voor affiliate als het als gewoon kanaal wordt meegenomen |
| **Drukke jaarwisseling 2025-2026** | Drie winkelopeningen, de start van Kameo, en meer reclame tegelijk | Moeilijk uit elkaar te halen. De winkelkolom moet het grootste deel opvangen. |
| **Een onverklaarde piek** | 1 week met +25% omzet zonder oorzaak in de data, bijvoorbeeld een grote zakelijke order | De audit moet hem vinden (zoals bij de demodata de week van 5 september 2022) |
| **Een meetbreuk** | Vanaf een bepaalde week in 2024 rapporteert `meta` 10% hogere kosten voor hetzelfde bereik (een andere manier van meten) | Een kleine onderschatting van de ROAS van Meta daarna. Lastig te zien. |
| **Ontbrekende weken** | 3 weken zonder gegevens voor `folders` (leeg, niet 0) | De datavoorbereiding moet een expliciete keuze maken |
| **Kleine kanalen** | `tiktok` en `pr_influencers` krijgen samen maar 4% van het budget | Zeer brede intervallen. Dat is eerlijk: zo'n klein kanaal is met een model nauwelijks te meten. |

## 6. Kolommenlijst

| Groep | Kolommen |
|---|---|
| Datum | `date` (maandag van de week) |
| Doel | `omzet` (= `omzet_slapen` + `omzet_beddengoed`) |
| Opsplitsingen van het doel | `omzet_slapen`, `omzet_beddengoed`, `omzet_winkel`, `omzet_online` |
| Media, kosten in € | `tv`, `radio`, `online_video`, `meta`, `tiktok`, `search_brand`, `search_generic`, `shopping_pmax`, `display`, `affiliate`, `folders`, `pr_influencers`, `kameo_media` |
| Media, bereik | `tv_grp`, `radio_grp`, `online_video_impressies`, `meta_impressies`, `tiktok_impressies`, `search_brand_klikken`, `search_generic_klikken`, `shopping_klikken`, `display_impressies`, `folders_oplage` |
| Zonder kosten | `email_sends` |
| Acties | `korting_basis_pct`, `extra_actie`, `extra_korting_pct`, `black_friday_week` |
| Winkels | `winkels_nl` |
| Extern, echte reeksen | `consumentenvertrouwen_grote_aankopen`, `prijsindex_woninginrichting`, `temperatuur_gem` |
| Kalender | `feestdag_week`, `schoolvakantie_aandeel`, `salarisweek`, `kameo_live` |
| Concurrentie | `concurrent_mediadruk` |
| Tussenstappen (níet als invoer) | `merkzoekopdrachten`, `website_sessies`, `afspraken`, `winkelbezoek`, `affiliate_omzet` |

Dat zijn ruim 45 kolommen. Het model gebruikt er straks maar een deel van. Juist die keuze (welke kanalen samenvoegen, wat weglaten) is een belangrijk deel van de oefening.

## 7. Bestanden die bij poort 4 ontstaan

| Bestand | Inhoud |
|---|---|
| `data/demo/swiss_sense_synthetisch.csv` | De dataset |
| `data/demo/swiss_sense_waarheid.md` | De werkelijke parameters per kanaal: precies wat in paragraaf 2 staat, plus de technische waarden voor naijleffect en verzadiging |
| Een script dat de dataset maakt, met een vast startgetal voor het toeval | Zodat je de dataset precies opnieuw kunt maken |

## 8. Toetscriterium

De opzet is geslaagd als het model:
- bij de grote kanalen (tv, meta, search_generic, shopping_pmax, folders) de werkelijke ROAS **binnen het 90%-interval** terugvindt;
- bij merkzoeken en affiliate **niet** in de valkuil trapt. Een hoge ROAS daar is fout;
- bij de kleine kanalen (tiktok, pr_influencers) **eerlijk brede intervallen** geeft, in plaats van een stellig maar onjuist getal;
- het aandeel van de basis tussen ongeveer 70 en 90% schat.

## 9. Wat nog openstaat voordat we de data maken

1. **De naam in deze openbare repository: besloten op 17 december 2026.** De gebruiker vindt het goed dat de naam Swiss Sense wordt gebruikt. De bestanden heten `swiss_sense_synthetisch.csv` en `swiss_sense_waarheid.md`. Bovenaan de waarheid en in de README komt dat het een **synthetische oefendataset** is, losjes gebaseerd op openbare informatie, en dat er geen echte cijfers van Swiss Sense in staan.
2. **De overige open vragen** (Kameo, winkel en online, productgroepen, regio's) heb ik ingevuld volgens de voorstellen uit de opzet: Kameo apart, één omzetkolom met opsplitsingen ernaast, slapen en beddengoed apart, alleen landelijk.
3. **Het downloaden van de echte CBS- en KNMI-reeksen** gebeurt bij poort 4. Lukt dat vanuit deze omgeving niet, dan bootsen we ze na en melden we dat.

---

## 10. Uitvoering (poort 4, 17 december 2026)

De gebruiker ging op 17 december 2026 akkoord met dit ontwerp. De dataset is gemaakt met `scripts/genereer_swiss_sense.py`:

- `data/demo/swiss_sense_synthetisch.csv`: 208 weken en 48 kolommen.
- `data/demo/swiss_sense_waarheid.md`: de werkelijke effecten. Niet openen of gebruiken bij het opstellen van de priors.
- `data/demo/bronnen/`: de echte reeksen van het CBS en het KNMI (CC BY 4.0).

**Waar de uitvoering afwijkt van het ontwerp, of het verder invult:**

| Onderwerp | Wat er gebeurde |
|---|---|
| Echte reeksen | Het CBS heeft de prijsindex in 2026 op een nieuw basisjaar gezet. We gebruiken de nieuwe tabel 86141NED (2025=100, categorie "Meubelen voor het huis"). December 2026 was nog niet gepubliceerd: daar is de waarde van november doorgetrokken, voor zowel het consumentenvertrouwen als de prijsindex. |
| Samenhang tussen kanalen | De eerste versie faalde in de audit. Online video liep vrijwel gelijk op met tv (r = 0,97), en Meta, email, display en Shopping volgden exact dezelfde actieweken. Dat was strakker dan het ontwerp bedoelde. Deze kanalen hebben daarom eigen variatie gekregen: budgetten die per blok van een paar weken verschuiven, eigen golven voor online video en display, en niet elke actie krijgt een extra mail. De bewust ingebouwde samenhang van tv en radio is gebleven (r = 0,76; het ontwerp noemde ongeveer 0,8). |
| Koopavonden | 4 per jaar. Effect: 2 procentpunt extra korting en 5 procentpunt meer online aandeel in die week. |
| Tv | Het effect loopt via het bereik (`tv_grp`). De prijs per GRP is in het vierde kwartaal 25% hoger en in de zomer 15% lager. Zo zie je prijsschommelingen terug in de verhouding tussen besteding en bereik. De golf van 2023 begint op de echte startdatum van de merkcampagne, 8 mei 2023. |
| Overige aannames | Prijzen per GRP en per 1.000 vertoningen, klikprijzen, de data van de winkelopeningen en de data van de zomervakanties zijn benaderingen. Ze staan in het script en in de waarheid. |

**Uitkomst van de audit (poort 4):** het oordeel is **WARN**: **geen blokkerende fouten**, wel 16 waarschuwingen. De rapporten staan in `docs/swiss-sense/poort4-audit/`. De belangrijkste waarschuwingen zijn precies de problemen die we bewust hebben ingebouwd:

- **Te veel parameters voor de data**: ongeveer 3,5 waarnemingen per parameter, terwijl de vuistregel minstens 10 is. Samenvoegen van kanalen is dus nodig.
- **Kameo en het aantal winkels starten tegelijk** (r = 0,86). Dat is de drukke jaarwisseling.
- **Weinig variatie** in het aantal winkels, de prijsindex en het consumentenvertrouwen. Het model leunt voor deze factoren grotendeels op de priors.
- **Ontbrekende weken bij folders.**
- **Een sterk seizoen.**
- **Geen experimenten** om het model aan te ijken.

Wat de audit **niet** vond: de bewust ingebouwde piek in de week van 16 juni 2025. Die valt binnen het normale schommelbereik. De audit markeert wel de twee Black Friday-weken van 2024 en 2025 als uitschieters; die hebben een bekende oorzaak (de actie).
