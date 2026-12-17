# Intake Swiss Sense (stap 2 van `/mmm-run`)

*17 december 2026. Op verzoek van de gebruiker beantwoord door Claude, in de rol van Swiss Sense. De antwoorden steunen op openbare informatie (`docs/swiss-sense/strategie.md`, `bedrijfsprofiel.md`) en, waar Swiss Sense het intern zou weten, op onderbouwde aannames. Elk antwoord heeft een label: **bevestigd** (openbare bron), **afgeleid** (logisch uit bronnen) of **aanname** (gekozen omdat de interne kennis ontbreekt).*

*Blinde toets: bij het invullen is níets gebruikt uit `data/demo/swiss_sense_waarheid.md`. Er staan dus geen effecten, naijltijden of ROAS-waarden in deze intake.*

## In het kort (in gewone taal)

**Wat wil Swiss Sense weten?** Swiss Sense geeft steeds meer geld uit aan online reclame: Google, Meta, TikTok, video en banners. De meeste bedden worden in de winkel verkocht. Google en Meta laten alleen zien wat er online wordt gekocht, dus niemand weet hoeveel winkelverkoop die online reclame oplevert. Dat is de vraag van dit onderzoek. Het antwoord bepaalt hoe het mediabudget voor 2027 wordt verdeeld.

**Wat gaan we doen?** We kijken naar vier jaar weekcijfers: omzet, wat er per week aan elk mediakanaal is uitgegeven, de acties en kortingen, het weer, de feestdagen en het aantal winkels. Een rekenmodel zoekt uit welk deel van de omzet door elk kanaal komt en welk deel er toch wel was geweest. Dat doen we twee keer: één keer voor de omzet in de winkel en één keer voor de omzet online. Zo zien we per kanaal wat het oplevert in de winkel, online en samen.

**Wat nemen we mee?** Veertien kanalen: tv, radio en folders (offline), en tien online kanalen, waaronder Google zoeken, Meta, TikTok, video, banners, affiliate, influencers, Kameo-campagnes en e-mail. Daarnaast nemen we alles mee wat de omzet beïnvloedt maar geen reclame is: korting, Black Friday, het aantal winkels, het consumentenvertrouwen, de prijzen, het weer, vakanties en feestdagen.

**Wat nemen we bewust níet mee?** Websitebezoek, afspraken en winkelbezoek. Die zijn een gevolg van reclame. Als je ze meeneemt, "verklaart" het model de omzet met het winkelbezoek en lijkt het alsof de reclame niets doet. Ook de opbrengst die Google en Meta zelf rapporteren gaat er niet in. Die gebruiken we alleen om te vergelijken.

**Waar moeten we op letten?**
- Tv en radio lopen meestal in dezelfde weken. Het model kan ze daardoor moeilijk uit elkaar houden.
- Tv zorgt ervoor dat meer mensen op "Swiss Sense" googelen. Zoeken op de merknaam lijkt daardoor beter te werken dan het doet.
- Affiliatekosten stijgen vanzelf als de verkoop stijgt, want het is een commissie.

**Welke aannames hebben we gedaan?** Swiss Sense publiceert geen omzet, mediabudgetten of interne cijfers. Die hebben we ingevuld met onderbouwde schattingen, en elke schatting staat hieronder als "aanname" gemarkeerd. Voor het budgetadvies gaan we uit van:
- een totaal budget dat gelijk blijft (ongeveer € 16,5 miljoen per jaar);
- tv die niet onder 60% van het huidige niveau zakt;
- geen kanaal dat meer dan verdubbelt.

## Samenvatting in een tabel

| Onderwerp | Keuze |
|---|---|
| Bedrijf | Swiss Sense, Nederland (synthetische oefendata) |
| Beslissing | Verdeling van het online mediabudget 2027 op basis van het totale effect (winkel + online). Beslismoment: de budgetronde in Q1 2027 |
| Hoofdmodel | Doel `omzet_winkel` (winkelomzet in euro per week) |
| Tweede model | Doel `omzet_online`, met dezelfde opzet, zodat per kanaal het effect in de winkel, online en samen zichtbaar wordt |
| Periode | 208 weken: 19 december 2022 tot en met de week van 7 december 2026 |
| Kanalen | 13 betaalde kanalen plus e-mail (zonder mediakosten) |
| Controlevariabelen | 11: korting, Black Friday, winkels, consumentenvertrouwen, prijzen, weer, kalender, concurrentie |
| Niet in het model | Tussenstappen (websitebezoek, afspraken, winkelbezoek, merkzoekopdrachten, affiliate-omzet) en de platformcijfers |
| Type | Greenfield: Swiss Sense heeft nog geen mediamodel |
| Regio's | Eén landelijke reeks, geen data per regio |

## A. Bedrijf en context

**A1. Bedrijf:** Swiss Sense B.V., Uden. *Bevestigd.*

**A2. Branche:** retail, slaapcomfort (bedden, boxsprings, matrassen en beddengoed). *Bevestigd.*

**A3. Markt:** Nederland. Swiss Sense zit ook in België, Denemarken, Duitsland en Oostenrijk, maar dit model gaat alleen over Nederland. *Bevestigd (landen); scope gekozen.*

**A4. Scope:** het hele Nederlandse bedrijf van Swiss Sense, beide productlijnen (slapen en beddengoed), in de winkel en online.
- De omzet van Kameo Sleep die via Swiss Sense loopt, zit erin. *Aanname.*
- Omzet is netto omzet exclusief btw, op orderdatum, inclusief verzendkosten en na korting. *Aanname: zo zou een retailer het normaal aanleveren.*

**A5. Seizoen:** ja, sterk.
- Hoogtepunten: de januarisale, het voorjaar (maart en april) en het najaar (september tot en met november), met Black Friday als piekweek.
- Dalen: de zomer en de weken vlak voor kerst. In december geeft men geld uit aan cadeaus, niet aan een bed.
- *Afgeleid uit de actiekalender (`actiekalender.md`) en gangbaar voor woonwinkels.*

**Strategische context** (zie `docs/swiss-sense/strategie.md`):
- Swiss Sense positioneert zich als slaapexpert met gratis persoonlijk advies. De afspraak in de winkel staat centraal.
- Na de herfinanciering van ruim € 100 miljoen in juli 2025 investeert het bedrijf extra in digitalisering: één klantprofiel en persoonlijke e-mails.
- Het nieuwe online merk Kameo Sleep is in november 2025 gestart.
- *Bevestigd.*

**Wat de directie wil weten:**
- Het digitale budget groeit. Swiss Sense wil weten of dat geld zich terugverdient, ook in de winkel, waar het grootste deel van de omzet zit.
- Volgens de platformcijfers (Meta, Google) lijken sommige online kanalen weinig op te leveren en merkzoeken juist heel veel. Men vertrouwt die cijfers niet, omdat ze de winkel niet zien.
- *Afgeleid uit de strategie; de twijfel aan de platformcijfers is een aanname.*

## B. Doelvariabele

**B1. Databestand:** `data/demo/swiss_sense_synthetisch.csv` (208 rijen, 52 kolommen).

**B2. Doel:** `omzet_winkel` voor het hoofdmodel en `omzet_online` voor het tweede model.
- Waarom twee modellen en niet één op `omzet`: met één model op de totale omzet krijg je per kanaal één ROAS (opbrengst per euro). Je ziet dan niet welk deel in de winkel landt.
- Het alternatief is één model met verkoopkanaal als extra dimensie. Dat is technisch netter, maar zwaarder om te fitten. Het zou hetzelfde antwoord moeten geven als beide modellen goed werken.

**B3. Eenheid:** 1 eenheid = € 1 omzet. Dit is een geldbedrag (monetary, EUR), dus de ROAS is direct "euro omzet per euro media".

**B5. Datumkolom:** `date`, de maandag waarop de week begint.

## C. Kanalen

**C1 en C2. Kanalen en labels:**

| Kolom | Label | Soort | Rol in het model | Toelichting |
|---|---|---|---|---|
| `tv` | Tv | offline | betaalde media | Grootste kanaal (ongeveer een derde van het budget). Golven van enkele weken. *Bevestigd dat tv het hoofdkanaal is; budget aanname* |
| `radio` | Radio | offline | betaalde media | Loopt meestal tegelijk met tv |
| `folders` | Folders | offline | betaalde media | Wekelijks huis-aan-huis. *Bevestigd* |
| `online_video` | Online video | online | betaalde media | YouTube en video op andere sites |
| `meta` | Meta (Facebook, Instagram) | online | betaalde media | Altijd aan, harder tijdens acties |
| `tiktok` | TikTok | online | betaalde media | Sinds maart 2024, klein. *Aanname over startdatum* |
| `search_brand` | Google zoeken op merknaam | online | betaalde media | Mensen die al "Swiss Sense" intypen |
| `search_generic` | Google zoeken algemeen | online | betaalde media | Zoekwoorden als "boxspring kopen" |
| `shopping_pmax` | Google Shopping en Performance Max | online | betaalde media | Productadvertenties, vooral beddengoed |
| `display` | Display (banners) | online | betaalde media | |
| `affiliate` | Affiliate (Daisycon) | online | betaalde media | Commissie per verkoop (6 à 8%). *Bevestigd* |
| `pr_influencers` | PR en influencers | online | betaalde media | Losse campagnes. *Bevestigd dat dit loopt* |
| `kameo_media` | Kameo Sleep-campagnes | online | betaalde media | Vanaf november 2025. *Bevestigd (start)* |
| `email_sends` | E-mail | online | eigen kanaal (organic) | Aantal verstuurde mails. Geen mediakosten, dus geen ROAS |

Voor de vraag "online naar winkel" zijn alle kanalen behalve tv, radio en folders online.

**Wat de kolommen meten:**
- De betaalde kanalen staan in euro's mediakosten per week, netto, exclusief btw en exclusief bureaukosten. *Aanname.*
- Tv staat óók in bereik (`tv_grp`: GRP's, het aantal keren dat de doelgroep de reclame zag, in procenten van die doelgroep). Het model gebruikt de kosten, zodat er een ROAS uitkomt. Prijsverschillen per jaar en per seizoen maken kosten wel een minder zuivere maat dan bereik. Dat noemen we in het rapport.

**C3. Kanalen die samen lopen** (deze zitten in de notities van de spec):
- **Tv en radio worden samen ingekocht** en lopen grotendeels in dezelfde weken. Het model kan ze daardoor moeilijk uit elkaar halen.
- **Tv stuwt het zoeken op de merknaam.** Merkzoeken lijkt daardoor beter te werken dan het doet. Een deel van het effect hoort bij tv. We houden merkzoeken toch als los kanaal, omdat Swiss Sense er een getal voor wil, en lezen de uitkomst met deze waarschuwing.
- **Affiliatekosten zijn een commissie op verkopen.** Ze stijgen dus vanzelf als de omzet stijgt, ook zonder extra effect. De ROAS van affiliate komt daardoor eerder te hoog uit. We houden het kanaal erin, met die waarschuwing.
- **Meta, display en search lopen harder in actieweken.** De controlevariabelen voor korting en Black Friday moeten die weken verklaren, anders krijgen die kanalen het effect van de actie.

**C4. Uitgesloten kanalen:** geen.
- TikTok, PR en influencers en Kameo lopen in weinig weken. Hun schatting zal breed (onzeker) zijn.
- Of we kanalen samenvoegen omdat er te weinig data is, beslissen we bij de causale specificatie (stap 6). De wens is de online kanalen apart te houden, omdat de hoofdvraag daarover gaat.

**C5. Regio's:** nee, één landelijke reeks.

## D. Seizoen en gebeurtenissen

**D1. Kolommen voor acties en kalender:**
- `korting_basis_pct`: vaste korting.
- `extra_korting_pct`: extra korting.
- `black_friday_week`
- `feestdag_week`
- `schoolvakantie_aandeel`
- `salarisweek`
- `extra_actie`: de naam van de actie, als tekst. Die kolom gaat niet zelf het model in; de kortingskolommen dekken hem af.

**D2. Pieken en dalen:** januarisale, voorjaar, Black Friday en het najaar als pieken; de zomer en de weken vóór kerst als dalen.

**D3. Gebeurtenissen in de periode:**

| Wanneer | Wat | Label |
|---|---|---|
| Mei 2023 | Grote merkcampagne met tv, radio, online video en social ("Doen wat je droomt, begint met een goed bed") | Bevestigd |
| Maart 2024 | Start TikTok | Aanname |
| Juli 2025 | Herfinanciering van ruim € 100 miljoen; meer budget voor digitaal | Bevestigd |
| November 2025 | Start Kameo Sleep (`kameo_live`) | Bevestigd |
| December 2025 tot en met mei 2026 | Vier nieuwe winkels (onder meer Maastricht, Assen en Emmen) | Deels bevestigd |
| 2024 tot en met 2026 | Folderkosten ontbreken in 3 weken; de folders liepen wel | Aanname (zo bekend bij marketing) |

Over de ontbrekende folderweken zegt Swiss Sense: de folders liepen gewoon. De kosten zijn alleen niet geboekt. Ze zijn dus niet nul. *Aanname.* Bij de voorbereiding vullen we die weken met het gemiddelde van de weken ervoor en erna. Met 0 invullen zou het folder-effect onterecht verlagen.

## E. Greenfield of brownfield

**E1:** greenfield. Swiss Sense heeft nog geen mediamodel en stuurt nu op platformcijfers en de omzet per winkel. *Aanname.*

## Zakelijke grenzen voor de budgetscenario's (stap 12)

Dit zijn aannames. Ze bepalen wat het advies mag voorstellen.

- **Het totale mediabudget voor 2027 is gelijk aan dat van het afgelopen jaar,** ongeveer € 16,5 miljoen. We bekijken ook een scenario met 10% meer en een met 10% minder.
- **Tv gaat niet onder 60% van het huidige niveau.** Contracten met zenders en de merkbekendheid zijn een vaste basis.
- **Geen kanaal gaat meer dan 2 keer omhoog.** Verder dan dat heeft het model geen data, en het zou gokken zijn.
- **Affiliate en e-mail worden niet herverdeeld.** Affiliate betaalt per verkoop; e-mail heeft geen mediakosten.

## Wat níet in het model gaat, en waarom

| Kolom | Reden |
|---|---|
| `website_sessies`, `afspraken`, `winkelbezoek`, `merkzoekopdrachten` | Tussenstappen (mediators): de weg waarlangs reclame werkt. Zet je ze erin als verklarende factor, dan meet je het effect van de media weg. Ze zijn wel bruikbaar om achteraf te controleren. |
| `affiliate_omzet` | Is de omzet zelf (een deel van de online omzet) |
| `meta_platform_omzet`, `google_*_platform_omzet` | Wat de platforms zelf rapporteren. Dient alleen ter vergelijking in het rapport |
| `tv_grp`, `*_impressies`, `*_klikken`, `folders_oplage` | Bereik van de kanalen. Het model gebruikt de kosten; het bereik dient voor controles, zoals een meetbreuk in de kosten |
| `omzet`, `omzet_slapen`, `omzet_beddengoed` | Andere uitsneden van de doelvariabele |
| `kameo_live` | Valt samen met `kameo_media`; het kanaal dekt het al af |

## Experimenten

Swiss Sense heeft in het voorjaar van 2025 een proef met Meta gedaan (Meta uit in 20% van de regio's). De uitkomst staat in de spec en ijkt het hoofdmodel. Op verzoek van de gebruiker (17-12-2026) wordt de stap waarin nieuwe experimenten worden gepland (stap 13) overgeslagen, en krijgt het rapport geen hoofdstuk over nieuwe proeven.
