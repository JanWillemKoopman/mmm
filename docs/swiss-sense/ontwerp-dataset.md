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

## 11. Aanpassing voor de hoofdvraag: online → winkel (17 december 2026)

**Waarom:** op 17 december 2026 is de hoofdvraag vastgesteld: *hoeveel winkelomzet leveren de online activiteiten op, en welke online activiteiten het meest?* In de eerste versie verdeelde het script de omzet van elk kanaal in een vaste verhouding over winkel en online, alleen afhankelijk van de productlijn. Daardoor zat er in de data geen echt verschil tussen kanalen in hoe ze de winkel bereiken. Een model kon die vraag dus niet beantwoorden, ook niet in theorie. De gebruiker koos voor de aanpassingen A, B en C hieronder. D (data per regio) is bewust niet gedaan.

### A. Elk kanaal krijgt een eigen route naar de winkel en naar online

Elk kanaal heeft nu twee routes, elk met een eigen naijleffect (adstock: hoe lang reclame na de uitzending nog doorwerkt) en een eigen verdeling. De totale ROAS per kanaal blijft zoals in paragraaf 2.

| Kanaal | Deel van het effect in de winkel | Halfwaardetijd online (weken) | Halfwaardetijd winkel (weken) |
|---|---|---|---|
| tv | 88% | 2 | 4 |
| radio | 85% | 1 | 2 |
| folders | 90% | 0 | 1 |
| online video | 80% | 1 | 3 |
| meta | 70% | 0 | 2 |
| tiktok | 60% | 0 | 2 |
| search merk | 75% | 0 | 1 |
| search generiek | 65% | 0 | 2 |
| shopping / PMax | 35% | 0 | 1 |
| display | 60% | 0 | 2 |
| affiliate | 10% | 0 | 0 |
| email | 50% | 0 | 1 |
| pr / influencers | 70% | 1 | 2 |
| kameo media | 60% | 0 | 1 |

De gedachte: wie online een bed bekijkt, koopt pas na een paar weken in de winkel. Daarom werkt de winkelroute langer na dan de online route. Shopping en affiliate trekken vooral mensen die al klaar zijn om online te kopen, en landen dus minder in de winkel.

De omzet bestaat nu uit vier cellen: slapen of beddengoed, maal winkel of online. De basisomzet (zonder media) valt voor 12% online bij slapen en 40% bij beddengoed, met 5 procentpunt extra in weken met een online koopavond. Over alles samen is 17,5% van de omzet online. Dat is iets onder de 20% die het ontwerp noemde: aanvaardbaar, en het past bij een bedrijf dat vooral in de winkel verkoopt.

**De klantreis werkt nu echt door.** Van de winkelomzet die online kanalen opleveren, loopt 40% via een online gemaakte afspraak (gemiddeld € 900 winkelomzet per afspraak) en 60% via mensen die zonder afspraak binnenlopen. Het winkelbezoek volgt uit de afspraken (85% komt opdagen) plus de binnenlopers. Daardoor bewegen `afspraken` en `winkelbezoek` echt mee met de online bestedingen. Ze blijven tussenstappen (mediators: de weg waarlangs reclame werkt). In het model van de winkelomzet horen ze dus **niet** als verklarende factor, maar je kunt er achteraf mee controleren of de route klopt.

### B. Wat de platforms zelf rapporteren

Er zijn vier kolommen bijgekomen die nabootsen wat Meta Ads en Google Ads zelf als opbrengst tonen: `meta_platform_omzet`, `google_search_brand_platform_omzet`, `google_search_generic_platform_omzet` en `google_shopping_platform_omzet`. Die zien alleen online aankopen. Ze rekenen zich ook aankopen toe die zonder de advertentie toch waren gekomen. Merkzoeken claimt bijvoorbeeld een flink deel van de online omzet die er toch al was.

Zo kan het eindrapport laten zien hoe ver de platformcijfers afwijken van het echte effect, inclusief de winkel. Dat is precies het argument waarom Swiss Sense een mediamodel wil. Deze kolommen zijn **geen invoer** van het model.

### C. Eén proef met Meta

Van 7 april tot en met 17 mei 2025 (6 weken) stond Meta uit in 20% van de regio's. Dit is een geo-holdout: een proef waarin een deel van de regio's de reclame niet krijgt, zodat je het verschil kunt meten. De landelijke Meta-besteding is in die weken 20% lager. Het resultaat staat in `data/demo/swiss_sense_experimenten.csv`, per testweek, voor de winkelomzet, de online omzet en het totaal. Het resultaat is gemeten over de testweken plus 4 naweken, met een standaardfout (de meetonzekerheid) van 25%.

Dit is de enige "waarheid" die wél in het model mag. Swiss Sense zou zo'n meting in het echt ook hebben, en het geeft het model een ijkpunt van buiten. Een kanttekening voor de realiteit: het gemeten effect is klein ten opzichte van de weekomzet. In het echt zou zo'n proef een flinke opzet nodig hebben om zo nauwkeurig te meten. Dit is aanname A16.

### Gevolg voor het model

- **Hoofdmodel:** doel `omzet_winkel`, met alle 14 kanalen en dezelfde controlevariabelen. De proef met Meta ijkt dit model.
- **Tweede model:** doel `omzet_online`, met dezelfde kanalen. Samen geven de twee modellen per kanaal het effect in de winkel, online en in totaal.
- **Toets achteraf:** de waarden per route staan in `data/demo/swiss_sense_waarheid.md`, paragraaf 2. Over alle online kanalen samen (incl. email) landt 59% van hun opbrengst in de winkel.

### Audit na de aanpassing

De audit (`mmm-workspace/audit/audit_report.md`) geeft weer **WARN, 0 blokkerende fouten en 16 waarschuwingen**. De waarschuwingen zijn dezelfde als in paragraaf 10, met één verschil: de proef met Meta telt nu mee. De waarschuwing over experimenten geldt dus alleen nog voor de andere kanalen. De samenhang tussen kanalen blijft laag: de hoogste VIF (een maat voor hoeveel een kanaal overlapt met de andere; boven 10 is een probleem) is 4,2 voor merkzoeken.

## 12. Afstemming op Google Trends (17 december 2026)

**De omzet volgt nu per maand het echte patroon van de zoekinteresse in "swiss sense".** De gebruiker leverde de Google Trends-reeks aan (Nederland, per maand, 2004 tot en met december 2026; `data/demo/bronnen/google_trends_swiss_sense_nl.csv`). Daarmee is de dataset herkenbaarder: wie Swiss Sense kent, ziet de bekende pieken terug.

Wat de reeks laat zien (2023–2025, maand ten opzichte van het jaargemiddelde):

| Jan | Feb | Mrt | Apr | Mei | Jun | Jul | Aug | Sep | Okt | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1,26 | 1,02 | 0,95 | 0,85 | 0,88 | 0,75 | 0,97 | 1,14 | 0,91 | 1,00 | 1,40 | 0,89 |

Pieken in januari (sale), augustus en november (Black Friday); dalen in juni en december. Het jaarniveau zakt licht: 51,9 (2023), 52,5 (2024), 49,8 (2025), 47,9 (2026).

**Wat er in het script is veranderd:**

1. **Seizoen:** het oude maandpatroon (aanname A13) is vervangen door de Trends-reeks. Omdat de zoekinteresse de acties al bevat, wordt per maand het gemiddelde effect van acties en kalender eruit gedeeld; basis × acties geeft dan weer het Trends-patroon. Het verschil tussen beddengoed en slapen blijft zoals in het oude patroon.
2. **Jaarniveau:** de vaste groei van 2% per jaar is vervangen door het jaarniveau van Trends, met elasticiteit 0,5 (de omzet beweegt half zo sterk mee als de zoekinteresse).
3. **Correctie per maand:** media dempen het seizoen iets. Met een correctiefactor per kalendermaand (`SEIZOEN_CORRECTIE`, in twee rondes bepaald) volgt de totale omzet het Trends-patroon.
4. **Merkzoekopdrachten** volgen per maand de Trends-reeks; tv bepaalt binnen de maand welke weken hoger zijn.
5. **Zomeractie** verschoven van eind juni–half juli naar eind juli–augustus, omdat de zoekinteresse in augustus piekt. De radio- en TikTok-golf van de zomer en de tv-golf van half september schuiven mee (naar eind juli en half augustus).

**Controle:** de omzet per maand en de Trends-reeks hangen nu samen met een correlatie van 0,97 (was 0,45). De merkzoekopdrachten volgen Trends met 0,96. Het patroon per maand van de omzet is gelijk aan dat van Trends (zie de tabel hierboven).

**Wat gelijk blijft:** de werkelijke effecten per kanaal (paragraaf 2 en 11), de omzet van gemiddeld € 200 miljoen per jaar, het mediabudget en de proef met Meta. De waarheid staat opnieuw in `swiss_sense_waarheid.md`.

