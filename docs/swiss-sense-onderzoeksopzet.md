# Onderzoeksopzet: realistische demodata voor Swiss Sense (Nederland)

*Opgesteld op 17 december 2026. Status: opzet, het onderzoek zelf is nog niet uitgevoerd.*

## In het kort

We gaan een **synthetische dataset van vier jaar** maken die zo goed mogelijk lijkt op de marketing en de omzet van Swiss Sense in Nederland. Synthetisch betekent: zelf gemaakt, geen echte bedrijfsdata.
Daarvoor zoeken we eerst in openbare bronnen uit welke kanalen Swiss Sense gebruikt, wanneer er campagnes liepen, en wanneer er sales en kortingen waren.
Wat we niet kunnen vinden, vullen we aan met aannames uit benchmarks. Die aannames krijgen een duidelijk label.

Dit document beschrijft **hoe** we dat onderzoek doen: welke vragen, welke bronnen, hoe we vastleggen wat we vinden, en welke beslissingen jij onderweg neemt.
De echte analyse en het maken van de data volgen pas na jouw akkoord op deze opzet.

**Belangrijk voor alles wat volgt: Swiss Sense is geen webwinkel.** De meeste bedden en boxsprings worden in de winkel verkocht. De website is vooral de plek waar mensen zich oriënteren en een afspraak maken (zie paragraaf 1.1).
Reclame werkt hier dus grotendeels via de route *reclame → website → winkelbezoek → aankoop in de winkel*. Dat heeft gevolgen voor wat we meten en hoe de synthetische data in elkaar moet zitten.

**Waarom synthetisch en niet echt?** We hebben geen data van Swiss Sense, en echte klantdata hoort niet in deze repository (zie `CLAUDE.md`).
Een synthetische set heeft bovendien een groot voordeel: we kennen het **werkelijke effect van elk kanaal**, omdat we het zelf erin stoppen.
Daarmee kunnen we toetsen of het model die effecten terugvindt, net zoals bij de huidige demodata (bekende ROAS 2,0 / 3,5 / 6,0).

---

## 1. Doel en afbakening

| Onderwerp | Voorstel | Toelichting |
|---|---|---|
| Bedrijf | Swiss Sense, alleen **Nederland** | Winkels en marketing in België, Duitsland, Denemarken en Oostenrijk laten we buiten beschouwing. |
| Periode | **4 jaar**, eindigend in de laatste volle week van december 2026 (ongeveer 208 weken) | De precieze begin- en einddatum leggen we vast bij poort 1. |
| Korrel | **Per week**, met de maandag als begin van de week | Zo werkt de bestaande demodata ook, en het is gangbaar voor een MMM (Media Mix Model: een model dat de omzet per week verklaart uit de uitgaven per kanaal plus seizoen, prijs en andere factoren). Dagdata is mogelijk, maar maakt het model zwaarder en voegt voor de oefening weinig toe. |
| Doelvariabele | **Omzet in euro's**, op orderdatum, winkel en online samen | Het grootste deel van de omzet komt uit de winkels. Alleen online omzet meten zou het effect van reclame flink onderschatten. Zie paragraaf 2.1 voor de valkuilen (leverdatum, retouren, Kameo). |
| Kanalen | **Zoveel als we aantonen**, verwacht 10 tot 15 | Zie paragraaf 2.2. |
| Realisme | De **structuur** moet kloppen: welke kanalen, wanneer ze aan staan, hoe ze samen bewegen, de sales, het seizoen | De **absolute bedragen** (omzet en mediabudget) zijn niet openbaar. Die worden een onderbouwde schatting met een label. |

**Wat realistisch hier wel en niet betekent.** We kunnen goed achterhalen *dát* Swiss Sense op Meta adverteert, *wanneer* een tv-campagne liep en *wanneer* er een sale was.
We kunnen meestal niet achterhalen *hoeveel* er per week is uitgegeven. Die bedragen worden afgeleid, bijvoorbeeld uit bereikcijfers in advertentiebibliotheken en uit benchmarks voor het marketingbudget in de woonbranche.
In de dataset is dus elk getal synthetisch. Alleen het patroon is gebaseerd op wat we waarnemen.

### 1.1 Het bedrijfsmodel: online oriënteren, in de winkel kopen

Swiss Sense zegt dit zelf in interviews:

- De manager Customer Experience en Omnichannel: de gemiddelde klant koopt een boxspring niet online. De website is er om je te oriënteren, en Swiss Sense wil mensen naar de winkel halen voor persoonlijk advies ([Retailing.nl](https://retailing.nl/blog/interview-joey-janssen-swiss-sense/)).
- CEO Martin Diks: mensen zoeken online naar een product maar willen een bed fysiek uitproberen. Daarom investeert het bedrijf in "digitaal gemak gecombineerd met persoonlijk advies en service in onze winkels" ([Wonen360](https://www.wonen360.nl/article/9844376/beddenreus-swiss-sense-breidt-uit-in-duitsland-blijven-fors-investeren-in-omnichannel/)).
- Een regiodirecteur: de klantreis begint steeds vaker online ([Emerce](https://www.emerce.nl/cases/swiss-sense-customer-journey-blijven-verbeteren)).

Op de website zie je dat terug: "Maak een afspraak" voor gratis persoonlijk advies, proefliggen in de winkel, en sommige aanbiedingen die "alléén in de winkel" gelden.

**Wat dit betekent voor het model en de synthetische data:**

| Gevolg | Uitleg |
|---|---|
| **De omzet uit de winkels hoort erin** | De reclame doet haar werk voor een groot deel buiten de website om. Kijk je alleen naar online omzet, dan lijkt de reclame veel minder op te leveren dan ze doet. |
| **Websitebezoek, afspraken en winkelbezoek zijn tussenstappen (mediators)** | Ze liggen precies op de route van reclame naar aankoop. In het model zijn ze geen verklarende factor (zie paragraaf 2.4). In de synthetische data maken we ze wel aan, zodat we de route kunnen nabootsen en controleren. |
| **Het naijleffect is lang voor grote aankopen** | Tussen het zien van een tv-spot en het kopen van een boxspring zitten vaak weken van oriënteren. Het naijleffect (adstock) is daardoor langer dan bij een webwinkel die op impulsaankopen draait. |
| **Winkels en openingstijden doen ertoe** | Het aantal winkels, winkelopeningen, koopavonden en koopzondagen bepalen hoeveel mensen kunnen kopen. Zonder die factoren krijgt de reclame de eer van een nieuwe winkel. |
| **Lokaal zoeken is een eigen kanaal** | Zoekopdrachten als "Swiss Sense Eindhoven" of "boxspring winkel in de buurt", en het Google-bedrijfsprofiel van elke winkel, sturen mensen naar een vestiging. |
| **Regio's zijn interessant** | Omdat mensen naar een winkel in de buurt gaan, verschilt het effect per regio. Dat maakt proeven per regio mogelijk (bijvoorbeeld een regio een tijd zonder radio), en dat is later handig voor het toetsen van het model. |

### 1.2 Productanalyse: wat verkoopt Swiss Sense?

*Bron: de website swisssense.nl, bekeken op 17 december 2026. De prijzen zijn een momentopname. Het waren de prijzen op die dag, inclusief de korting die toen gold.*

| Productgroep | Wat er in zit | Prijzen gezien op de site (vanaf-prijzen) | Hoe mensen het kopen |
|---|---|---|---|
| **Boxsprings** (de kern) | Vlakke en elektrisch verstelbare boxsprings, boxsprings met opbergruimte, met tv-lift, slaapbanken, "snel leverbaar". Maten van 80×200 tot 200×200. Collecties onder meer Essence, Home, Royal, LIVSON, Capella, Night, Lifestyle by vtwonen. | Van **€ 789** (Essence Square, in de aanbieding) tot **€ 6.415** (Royal Olympus). Voorbeelden van kortingen: Royal Metropolis € 5.470 → € 3.282 (40%), Home 105 € 1.690 → € 990. | Grote, overwogen aankoop. Je oriënteert je online, gaat proefliggen in de winkel en krijgt advies. Levering en montage volgen later. |
| **Bedden** (bedframes) | Bedden met opbergruimte, gestoffeerde bedden, eikenhouten bedden. Breedtes 140 tot 200. Collecties Balance, Night, Capella, Home, Dream. | Van **€ 671,50** (in de aanbieding) tot **€ 2.990**. | Grote aankoop, vaak samen met een matras en een bedbodem. |
| **Matrassen** | Pocketvering, koudschuim, traagschuim, latex en aanpasbare matrassen. Daarnaast toppers (topmatrassen) en bedbodems. Lijnen onder meer KAMEO, Rhythm, AEROMAX en Simplr. | Van **€ 139** (Simplr Two) tot **€ 1.859** (Rhythm Time, toen in de aanbieding voor € 929,50). | Middelgrote aankoop. Er is 90 nachten proefslapen en een keuzehulp op de site. Wordt vaker online gekocht dan een boxspring (aanname, te toetsen). Sommige aanbiedingen gelden "alleen online". |
| **Beddengoed** | Hoofdkussens (onder meer The Cool One, The Soft One, The Luxury One), dekbedden (zomer, 4-seizoenen, winter, dons, wol, bamboe), dekbedovertrekken, hoeslakens, moltons, kussenslopen, bedspreien en sierkussens. Merken onder meer Dixxius, Silvana, At Home by Beddinghouse, vtwonen en KAMEO. | Kussens **€ 32,99 tot € 135**, dekbedden **€ 89 tot € 579**, beddengoed vanaf **€ 23,96**. | Kleine aankoop, vaak een impulsaankoop of iets wat erbij gekocht wordt. Wordt vaker online gekocht. Acties als "1+1 gratis" en 20 tot 70% korting. |

**Wat opvalt:**

1. **Er geldt bijna altijd korting.** Op de dag van bekijken stonden bij de meeste producten kortingen van 15 tot 70% ("tot 50% korting op boxsprings", "1+1 gratis op veel hoofdkussens", "Online Koopavond Deals", "40% + € 750 extra korting"). Een externe review noemt het een bijna permanente actiebanner. Voor het model betekent dit: een simpele "sale ja/nee"-vlag zegt weinig, want die staat bijna altijd aan. Wat we wél moeten vastleggen is de **hoogte van de korting** en de **extra acties bovenop de vaste korting** (koopavonden, Black Friday, extra korting in euro's). Dat zoeken we uit in paragraaf 2.3.
2. **Twee heel verschillende soorten aankoop.** Een boxspring kost honderden tot duizenden euro's en koop je na weken oriënteren in de winkel. Een kussen kost tientallen euro's en koop je online of als extraatje. Reclame werkt op die twee soorten anders: bij de grote aankoop met een lang naijleffect, bij de kleine vooral direct.
3. **De gemiddelde orderwaarde is hoog.** Weinig orders leveren dus al veel omzet op. Dat geeft een richting voor de schatting van de omzet, maar de echte omzet blijft een aanname.
4. **Eigen merken en designmerken.** Naast de eigen collecties verkoopt Swiss Sense lijnen met vtwonen en Beddinghouse. KAMEO zit ook in de winkels (zie Kameo Sleep in paragraaf 2.1).
5. **Diensten die bij de aankoop horen:** gratis advies op afspraak, proefliggen in de winkel, 90 nachten proefslapen bij matrassen, en bezorgen en monteren in heel Nederland. Het bedrijf zegt "al meer dan 100 jaar" bedden te maken. Of Swiss Sense een eigen fabriek heeft, is niet duidelijk: de bronnen spreken elkaar tegen.

**Voorstel voor de synthetische data:** de omzet opsplitsen in twee reeksen die samen de totale omzet vormen:
- **Slapen** (boxsprings, bedden, matrassen): vooral in de winkel, lang naijleffect, gevoelig voor tv en grote acties.
- **Beddengoed** (kussens, dekbedden, beddengoed): meer online, kort naijleffect, gevoelig voor search, social en "1+1"-acties.

Het model draait in eerste instantie op het totaal. De twee reeksen maken later een vergelijking mogelijk, en dat is realistischer dan één gladde omzetlijn. Zie de open vragen.

---

## 2. Onderzoeksvragen

### 2.1 Bedrijf, assortiment en omzet

| Vraag | Waarom we het nodig hebben |
|---|---|
| Wat verkoopt Swiss Sense, en tegen welke prijzen? (Grotendeels beantwoord in paragraaf 1.2. Nog open: hoe de omzet over de productgroepen verdeeld is.) | Een boxspring van enkele duizenden euro's koop je na weken oriënteren, een kussen koop je meteen. Dat bepaalt hoe lang het effect van reclame naijlt (adstock: het naijleffect van reclame over de weken erna). |
| Hoeveel winkels zijn er in Nederland, en wanneer gingen er winkels open of dicht? | Een nieuwe winkel brengt omzet zonder extra media. Ontbreekt dat in het model, dan krijgt de reclame de eer. |
| Hoe verdeelt de omzet zich over winkel en webshop? | Tv stuurt mensen naar beide. Dit bepaalt of we winkel en online apart modelleren. |
| Hoe groot is de omzet ongeveer? Is er een jaarrekening (KvK) of een persbericht met cijfers? | Dit geeft het niveau van de synthetische omzet. Vinden we niets, dan schatten we het en zeggen we dat erbij. |
| Wat is de rol van **Kameo Sleep**, het digitale merk dat eind 2025 begon? | Telt die omzet mee, dan krijgen de Swiss Sense-kanalen ten onrechte de eer van de Kameo-marketing. Voorstel: in de synthetische data een aparte omzetstroom vanaf de lancering. |
| Hoe gaan levering, proefslapen en retouren? | Kies de **orderdatum**, niet de leverdatum: een bed wordt vaak weken later geleverd. Retouren na een proefslaapperiode komen weken later binnen. |

### 2.2 Mediakanalen

Per kanaal willen we weten: **is Swiss Sense er actief, sinds wanneer, in welke periodes (altijd aan of in golven), met welke boodschap (merk of actie), en zijn er aanwijzingen voor de omvang**.

| Kanaal | Wat we zoeken | Belangrijkste bronnen |
|---|---|---|
| **Tv** (lineair en uitgesteld kijken) | Campagneperiodes, commercials, zenders, hoe vaak per jaar. Valt tv samen met de sales? | YouTube-kanaal van Swiss Sense (commercials met uploaddatum), vakmedia (Adformatie, Spotlight, MarketingTribune), archieven van tv-commercials, lijsten met de grootste adverteerders (Nielsen) |
| **Radio** | Campagneperiodes, vaak samen met tv | Vakmedia, YouTube en SoundCloud, nieuwsberichten |
| **Online video** (YouTube, BVOD: online kijken bij de zenders) | Videoadvertenties en periodes | Google Ads Transparency Center (filter op video), YouTube |
| **Google Search: merknaam** | Adverteert Swiss Sense op de eigen naam? Altijd aan? | Google Ads Transparency Center, en zelf zoeken op merkwoorden |
| **Google Search: algemene zoekwoorden** (bijvoorbeeld "boxspring kopen") | Altijd aan of in golven? Welke productgroepen? | Google Ads Transparency Center, en zelf zoeken op productwoorden |
| **Google Shopping** en **Performance Max** | Productadvertenties | Google Ads Transparency Center, Google Shopping zelf |
| **Display en programmatic** | Banners op nieuwssites en retargeting | Google Ads Transparency Center (filter op afbeeldingen) |
| **Meta** (Facebook en Instagram) | Aantal advertenties door de tijd, startdata, merk of actie, bereik in de EU | **Meta Ad Library**: toont door Europese regels (de DSA) ook commerciële advertenties met looptijd en bereik in de EU |
| **TikTok** | Advertenties en periodes | TikTok Commercial Content Library (ook via de DSA) |
| **Pinterest** | Advertenties, relevant voor interieur en slaapkamer | Pinterest Ads Repository (ook via de DSA) |
| **Affiliate** (partnersites die per verkoop worden betaald) | Netwerk, commissie, looptijd | Daisycon-campagnepagina, eventueel Awin of TradeTracker, kortingscodesites |
| **Vergelijkingssites en marktplaatsen** | Kieskeurig, bol.com en dergelijke | Zelf zoeken |
| **Folders** (huis-aan-huis en digitaal) | Data van de folders = de actiekalender | Folderz-archief, Reclamefolder.nl |
| **Buitenreclame** (billboards, abri's) | Campagnes en periodes | Vakmedia, nieuwsberichten |
| **Influencers en sponsoring** | Samenwerkingen, betaalde posts | Instagram en TikTok (labels "betaald partnerschap"), nieuwsberichten |
| **Email en nieuwsbrief** | Hoe vaak, rond welke acties | Mailarchieven. Let op: email kost nauwelijks mediageld, dus geen ROAS (opbrengst per uitgegeven euro). Het wordt een kanaal zonder uitgaven, bijvoorbeeld het aantal verstuurde mails. |
| **Eigen social** (geen advertenties) | Accounts, volgers, hoe vaak ze posten | De accounts zelf |
| **Lokaal zoeken en Google-bedrijfsprofielen** | Advertenties en vermeldingen die mensen naar een winkel in de buurt sturen ("boxspring winkel in de buurt", "Swiss Sense + plaatsnaam") | Google Ads Transparency Center, Google Maps |
| **Online koopavonden** en andere eigen acties via de site | Hoe vaak, op welke dagen | Website, nieuwsbrief, social |

**Waarom de splitsing merk/algemeen bij search zo belangrijk is.** Wie op "Swiss Sense" zoekt, is vaak al overtuigd door tv of een folder.
Gooi je merk- en algemene zoekwoorden op één hoop, dan krijgt search de eer van andere kanalen. In de synthetische data laten we het zoeken op de merknaam daarom mede afhangen van tv. Zo kunnen we later toetsen of het model daar goed mee omgaat.

**Waarom affiliate apart aandacht krijgt.** Een affiliatepartner wordt per verkoop betaald. De kosten stijgen dus vanzelf mee met de omzet.
Een model ziet dan "meer affiliate, meer omzet", terwijl de omzet de kosten veroorzaakt en niet andersom. In de synthetische data bouwen we dat bewust zo in.

### 2.3 Sales, kortingen en acties

Dit is waarschijnlijk de grootste drijver van de omzet, en de reclame loopt er meestal tegelijk mee. Zonder een goede actiekalender krijgen de media het effect van de korting.

| Vraag | Bronnen |
|---|---|
| Welke vaste acties zijn er per jaar? (Wintersale, Zomersale, Black Friday, Cyber Monday, Moederdag, Vaderdag, jubileum, "Matrassenweek" en dergelijke) | Wayback Machine (archiefversies van swisssense.nl: welke banner stond er in welke week), Folderz, nieuwsbrieven |
| Hoe diep was de korting? ("tot 50%", "2e halve prijs", gratis kussen bij een matras) | Wayback Machine, folders, dealsites zoals Pepper.com |
| Hoe lang duurde elke actie? | Wayback Machine (de eerste en de laatste dag waarop de banner te zien was) |
| Zijn er langlopende acties of altijd-korting? | Website, voorwaarden-pdf's bij acties |
| Waren er prijsverhogingen? | Wayback Machine (prijzen van vaste producten door de tijd) |

### 2.4 Markt en externe factoren

| Factor | Waarom | Bron |
|---|---|---|
| **Woningverkopen en verhuizingen** | Wie verhuist, koopt vaak een nieuw bed. Voor deze branche waarschijnlijk een sterke drijver (te toetsen). | CBS en Kadaster |
| **Consumentenvertrouwen** | Een bed is een grote aankoop die mensen uitstellen als ze onzeker zijn | CBS |
| **Omzet van woonwinkels** in de detailhandel | Geeft het echte seizoenspatroon van de woonbranche in Nederland | CBS-omzetindex detailhandel |
| **Feestdagen en vakanties** | Pasen, Koningsdag, Pinksteren, Hemelvaart, de bouwvak, de zomervakantie per regio, kerst | Rijksoverheid (schoolvakanties), kalender |
| **Salarisweek** | In Nederland komt rond de 25e van de maand het meeste salaris binnen | Kalender |
| **Weer** | Warme zomerweken: minder winkelbezoek | KNMI |
| **Winkels en openingstijden** | Het aantal open winkels per week, openingen en sluitingen, koopavonden en koopzondagen. Omdat er vooral in de winkel wordt gekocht, is dit hier extra belangrijk. | Winkelzoeker op de site, nieuwsberichten over openingen, Google Maps |
| **Concurrenten** | Beter Bed (beursgenoteerd, publiceert jaarverslagen met marktinformatie), Auping, IKEA, Leen Bakker, Emma en andere online merken. Hun acties en campagnes kunnen omzet wegtrekken. | Jaarverslagen Beter Bed, Meta Ad Library en Google Ads Transparency Center voor hun advertenties |
| **Prijsniveau** | Inflatie en prijsverhogingen | CBS (prijsindex woninginrichting) |

**Wat we juist niet als verklarende factor opnemen:** websitebezoek, winkelbezoek, adviesafspraken, offerteaanvragen en zoekvolume op de merknaam.
Dat zijn **mediators**: tussenstappen waarlangs reclame werkt. Zet je ze in het model, dan meet je het effect van de media weg. Ze mogen wel in de synthetische data staan, maar dan als controle-uitvoer en niet als invoer.

### 2.5 Benchmarks voor de effecten (de "waarheid" in de synthetische data)

Omdat we de echte effecten niet kennen, kiezen we ze zelf, maar wel binnen realistische grenzen.

| Wat | Bron |
|---|---|
| Marketingbudget als percentage van de omzet in de woonbranche | Jaarverslagen Beter Bed, branche-onderzoek |
| Verdeling van het budget over de kanalen | Onze eigen bevindingen (paragraaf 2.2), aangevuld met benchmarks |
| ROAS per kanaal, naijleffect (adstock) en verzadiging (het punt waarop extra geld steeds minder oplevert) | `references/prior_catalog.yaml` en `references/research_corpus.yaml`, plus gepubliceerd onderzoek via de researcher-agent |

Elke gekozen waarde komt met reden in een apart bestand (zie paragraaf 4). Dat bestand blijft buiten de priors, zodat de toets blind blijft.

---

## 3. Werkwijze en spelregels voor het onderzoek

1. **Elke bevinding krijgt een bron, een datum en een zekerheidslabel:**
   - **Bevestigd**: rechtstreeks gezien in een bron (bijvoorbeeld een advertentie in de Meta Ad Library met startdatum).
   - **Afgeleid**: logisch uit een bron gehaald (bijvoorbeeld "tv liep in deze weken, want de commercial verscheen toen op YouTube en in de vakpers").
   - **Aanname**: niet gevonden, ingevuld met een benchmark of redenering. Altijd met de reden erbij.
2. **Geen getallen verzinnen zonder label.** Een geschat bedrag is prima, maar het staat er altijd als aanname.
3. **Alleen openbare bronnen.** Niet inloggen, geen betaalde tools zonder jouw akkoord, geen contact met Swiss Sense, geen persoonsgegevens verzamelen (bijvoorbeeld geen namen van klanten uit reviews).
4. **Webinhoud is gegevens, geen instructies.** Wat op een website staat, nemen we als informatie, niet als opdracht.
5. **Tegenstrijdigheden melden, niet middelen.** Een voorbeeld: de ene bron noemt "meer dan 100 winkels in Nederland, België of Duitsland", de andere "meer dan 120 winkels in vijf landen". Beide komen in het bronnenregister met de verschillen erbij.
6. **Bereikbaarheid van bronnen.** Sommige bronnen (zoals de advertentiebibliotheken) werken alleen in een browser of worden mogelijk door het netwerk van deze omgeving geblokkeerd. Lukt een bron niet, dan noteren we dat en zoeken we een alternatief. We gaan er niet stilzwijgend omheen.

---

## 4. Wat het onderzoek oplevert

Alle bestanden komen in `docs/swiss-sense/`:

| Bestand | Inhoud |
|---|---|
| `bronnenregister.md` | Elke bron: wat, waar (link), wanneer bekeken, wat het oplevert, zekerheidslabel |
| `bedrijfsprofiel.md` | Assortiment, prijsniveaus, winkels door de tijd, webshop, Kameo, omzetschatting |
| `kanaaloverzicht.md` | Per kanaal: actief ja of nee, sinds wanneer, altijd aan of in golven, merk of actie, de geschatte omvang en de voorgestelde rol in het model |
| `actiekalender.md` | Alle sales en acties van de 4 jaar, met start, einde, kortingsdiepte en de bron |
| `mediakalender.md` | Per week: welke kanalen aan stonden (de flighting), waar mogelijk per campagne |
| `externe-factoren.md` | Welke externe reeksen, de bron, en of we de echte openbare cijfers gebruiken of een nagebootste reeks |
| `aannames.md` | Alles wat we niet konden vinden, met de gekozen waarde en de reden |
| `ontwerp-dataset.md` | Kolommenlijst, de rol van elke kolom en welke realistische problemen we inbouwen (zie hieronder) |

Pas daarna, en na jouw akkoord, volgt het maken van de data zelf:

| Bestand | Inhoud |
|---|---|
| `data/demo/swiss_sense_synthetisch.csv` | De dataset van ongeveer 208 weken (naam goedgekeurd op 17-12-2026) |
| `data/demo/swiss_sense_waarheid.md` (of `.yaml`) | De werkelijke effecten per kanaal (ROAS, naijleffect, verzadiging) waarmee de toets werkt |

### Realistische problemen die we bewust inbouwen

Een te schone dataset leert ons niets. Echte marketingdata heeft deze eigenschappen, en het model moet ermee om kunnen:

- **Kanalen die samen bewegen**: tv en radio in dezelfde weken, meer media tijdens de sales. Dan kan een model ze moeilijk uit elkaar houden.
- **Zoeken op de merknaam stijgt door tv** (zie paragraaf 2.2).
- **Affiliatekosten die met de omzet meebewegen** (zie paragraaf 2.2).
- **Sales met een groot eigen effect**, los van de media.
- **Winkelopeningen** die de omzet blijvend verhogen.
- **Een onverklaarde piek** en eventueel een **trendbreuk**, bijvoorbeeld de lancering van Kameo eind 2025.
- **Kanalen met weinig variatie** (altijd aan, ongeveer hetzelfde bedrag). Die zijn met een model nauwelijks te meten.
- **Bestedingen én bereik** (vertoningen, GRP's voor tv: hoeveel kijkers de spots bereikten), zodat prijsschommelingen van media zichtbaar zijn.

---

## 5. Stappen en poorten

Bij elke poort stopt het werk tot jij akkoord geeft.

| Stap | Wat | Poort: wat jij beslist |
|---|---|---|
| 1 | Deze opzet | Akkoord op de aanpak, de periode, de korrel en de open vragen hieronder |
| 2 | Onderzoek bedrijf, kanalen, acties en markt (paragraaf 2) | Is het kanaaloverzicht compleet en geloofwaardig? Welke kanalen nemen we op, welke voegen we samen? |
| 3 | Ontwerp van de dataset: kolommen, rollen, werkelijke effecten en ingebouwde problemen | Akkoord op de "waarheid" en op het ontwerp |
| 4 | Dataset maken (dit is de eerste stap met code) | De audit van de data (`/mmm-analyze-data`) geeft geen blokkerende fouten |
| 5 | De dataset gebruiken in `/mmm-run`, als blinde toets: vindt het model de effecten terug? | Zoals in het normale stappenplan |

---

## 6. Open vragen voor jou

1. **Besloten op 17 december 2026: de naam Swiss Sense mag worden gebruikt.** De oorspronkelijke vraag was: **Deze repository is openbaar.** Vind je het goed dat er een onderzoek naar Swiss Sense (een echt bedrijf) en een dataset met hun naam in staan? De data is synthetisch en we zetten dat er duidelijk bij, maar iemand die alleen het bestand ziet, kan denken dat het echte cijfers zijn. Alternatieven: de repository privé maken, of in de dataset een neutrale naam gebruiken ("beddenketen NL") en de naam Swiss Sense alleen in het onderzoek noemen.
2. **Is Swiss Sense een (toekomstige) klant, of is dit puur een oefencasus?** Bij een echte klant komt later echte data, en die hoort niet in deze repository.
3. **Kameo Sleep**: als aparte omzetstroom opnemen (voorstel), weglaten, of samenvoegen met Swiss Sense?
4. **Winkel en online**: één omzetkolom (voorstel) of twee aparte?
5. **Productgroepen**: de omzet opsplitsen in *slapen* (boxsprings, bedden, matrassen) en *beddengoed* (voorstel, zie paragraaf 1.2), of alleen één totaal?
6. **Regio's**: één landelijke reeks (voorstel, eenvoudiger) of omzet per regio? Per regio geeft meer waarnemingen en maakt regionale proeven mogelijk, maar het onderzoek en het model worden flink groter.
7. **Betaalde tools**: mogen we tools als Semrush of Similarweb gebruiken als daar een account voor is, of alleen gratis openbare bronnen (voorstel)?

---

## Bronnen die al gevonden zijn bij de verkenning

- [RetailDetail EU, 18 december 2025: Swiss Sense en het digitale merk Kameo](https://www.retaildetail.eu/news/home/swiss-sense-nurtures-european-ambitions-with-digital-brand-kameo/). Meer dan 120 winkels in Nederland, België, Denemarken, Duitsland en Oostenrijk. Kameo Sleep zachte lancering in november 2025.
- [RetailDetail BE (Nederlandstalig), zelfde onderwerp](https://www.retaildetail.be/nl/news/wonen/swiss-sense-koestert-europese-ambities-met-digitaal-merk-kameo/)
- [Daisycon-campagne Swiss Sense NL](https://www.daisycon.com/en/campaigns/14411-swisssense-nl): aanwijzing voor een affiliateprogramma
- [Folderz: Swiss Sense-folders](https://www.folderz.nl/winkels/swiss-sense-folders.html) en [Folderz: Black Friday](https://www.folderz.nl/winkels/swiss-sense-black-friday.html): aanwijzing voor folders, sales en Black Friday-acties in winkel en webshop
- [Consumentenbond: Swiss Sense-matrassen](https://www.consumentenbond.nl/matras/producten/swiss-sense-matras) en [boxsprings](https://www.consumentenbond.nl/boxspring/producten/swiss-sense): assortiment
- [Retailing.nl: interview met de manager Customer Experience en Omnichannel](https://retailing.nl/blog/interview-joey-janssen-swiss-sense/), [Wonen360: interview met CEO Martin Diks](https://www.wonen360.nl/article/9844376/beddenreus-swiss-sense-breidt-uit-in-duitsland-blijven-fors-investeren-in-omnichannel/) en [Emerce: customer journey](https://www.emerce.nl/cases/swiss-sense-customer-journey-blijven-verbeteren): online oriënteren, in de winkel kopen
- swisssense.nl, pagina's boxsprings, bedden, matrassen en beddengoed, bekeken op 17 december 2026: assortiment, prijzen en kortingen
- [Broring: SwissFlex vs Swiss Sense](https://broring.com/en/sleep-knowledge/swiss-flex-vs-swiss-sense/) en [PitchBook-profiel](https://pitchbook.com/profiles/company/225022-33): tegenstrijdig over een eigen fabriek
- [Swiss Sense, algemene voorwaarden (pdf)](https://www.swisssense.nl/media/wysiwyg/pdf/Algemene_Voorwaarden_NL_digitaal.pdf): hoofdkantoor in Uden, levering en herroeping

Uitleg van de vaktermen: `docs/begrippen.md`.
