# Kanaaloverzicht Swiss Sense (Nederland)

*Ronde 1, 17 december 2026. De codes [B1] enzovoort verwijzen naar `bronnenregister.md`.*

## Conclusie

**Swiss Sense is een typische adverteerder die op tv drijft, met een brede digitale mix eromheen.** Tv is al sinds minstens 2017 elk jaar te zien. De campagne van mei 2023 combineerde tv met radio, online video, social en materiaal in de winkel.
Daarnaast zijn er folders, affiliate, PR met influencers en vrijwel altijd lopende kortingsacties.

**Wat we nog níet weten** zijn de digitale kanalen in detail (search, social en display per periode). De openbare advertentiebibliotheken waarmee je dat ziet, kunnen we vanuit deze omgeving niet openen (zie `bronnenregister.md`, "Bronnen die niet werkten").

## Per kanaal

| Kanaal | Actief? | Bewijs | Patroon (altijd aan of in golven) | Voorstel voor de synthetische data | Rol in het model |
|---|---|---|---|---|---|
| **Tv** | Ja | Campagnes in 2017, 2018, 2019, 2020 en mei 2023 [B8][B9][B10] | In golven van enkele weken, meerdere keren per jaar (afgeleid: een voorjaarscampagne, campagnes rond acties) | Golven van 3 tot 6 weken, 4 à 6 keer per jaar, plus een extra golf rond Black Friday. Bestedingen en GRP's (hoeveel kijkers de spots bereikten). | Betaalde media, lang naijleffect |
| **Radio** | Ja | Campagne mei 2023 [B8] | Valt grotendeels samen met tv (afgeleid) | Grotendeels in dezelfde weken als tv. Dat is realistisch, maar maakt het uit elkaar halen lastig. Ook een paar golven met alleen radio rond acties. | Betaalde media |
| **Online video** (YouTube, online kijken bij de zenders) | Ja | Campagne mei 2023 [B8], online snippets in 2018 [B10] | Rond de tv-golven, met een lager pitje ertussen (aanname) | Grotendeels in dezelfde weken als tv, plus een laag basisniveau | Betaalde media |
| **Social: Meta** (Facebook, Instagram) | Ja | "Diverse social ads" in 2023 [B8], social in 2018 [B10] | Altijd aan, met pieken rond acties (aanname, de Meta Ad Library kon niet worden geopend) | Altijd aan, met pieken bij acties. Ook campagnes met een catalogus (productadvertenties). | Betaalde media |
| **Social: TikTok en Pinterest** | Onbekend | Niet gevonden | – | Optioneel: TikTok klein, vanaf 2024 (aanname, eerst controleren) | Betaalde media |
| **Google Search: merknaam** | Zeer waarschijnlijk | Niet kunnen controleren (de transparantiepagina van Google is leeg) | Altijd aan (aanname, gangbaar voor een merk van deze omvang) | Altijd aan. Het aantal zoekopdrachten op de merknaam stijgt mee met tv en acties. | Apart van algemeen zoeken. Voorzichtig mee omgaan: de vraag wordt grotendeels door andere kanalen gemaakt. |
| **Google Search: algemene zoekwoorden** | Zeer waarschijnlijk | Idem | Altijd aan, hoger in het hoogseizoen (aanname) | Altijd aan, met seizoenspatroon | Betaalde media |
| **Google Shopping en Performance Max** | Waarschijnlijk | Idem | Altijd aan (aanname) | Altijd aan, vooral beddengoed en matrassen | Betaalde media |
| **Display en programmatic** (incl. retargeting) | Waarschijnlijk | Idem | Golven rond acties (aanname) | Golven rond acties | Betaalde media |
| **Lokaal zoeken en Google-bedrijfsprofielen** | Ja (profielen) | Winkels staan op Google Maps en openingstijdensites | Altijd aan | Niet als apart kanaal met kosten (zit in search). Wel: het aantal winkels als externe factor. | – |
| **Affiliate** (Daisycon) | Ja | Programma met 6 tot 8% commissie [B12], kortingscodesites | Altijd aan. De kosten bewegen mee met de omzet. | Kosten = commissie × een deel van de online omzet. Dus juist níet als oorzaak opgezet, maar als gevolg. | Voorzichtig: geen gewone ROAS (opbrengst per uitgegeven euro). Bespreken bij poort 3. |
| **Folders** (huis-aan-huis en digitaal) | Ja | Wekelijkse folder in 2026, Black Friday-folder [B13] | Vrijwel wekelijks, soms een gat | Wekelijkse kosten met pieken bij grote acties en enkele weken zonder folder | Betaalde media, kort naijleffect |
| **PR en influencers** | Ja (2021), nu onbekend | LEWIS sinds 2021 [B11] | Losse acties | Klein, onregelmatig budget | Betaalde media of weglaten (te klein om te meten, bespreken bij poort 3) |
| **Email en nieuwsbrief** | Ja | Een welkomstvoucher van € 10 bij aanmelding voor de nieuwsbrief (Duitse site) [B15] | Wekelijks, extra rond acties (aanname) | Het aantal verstuurde mails, **geen** kosten | Geen betaalde media en dus geen ROAS |
| **Buitenreclame** | Onbekend | Niet gevonden | – | Niet opnemen tot er bewijs is | – |
| **Materiaal in de winkel** | Ja | Campagnes 2018 en 2023 [B8][B10] | Bij campagnes | Niet als kanaal (werkt alleen bij mensen die al in de winkel zijn) | – |

## Voorlopige kanaallijst voor de synthetische dataset

12 kolommen met kosten, plus 1 zonder kosten:

1. `tv`: met daarnaast `tv_grp`
2. `radio`
3. `online_video`
4. `meta`
5. `tiktok` (optioneel)
6. `search_brand`
7. `search_generic`
8. `shopping_pmax`
9. `display`
10. `affiliate` (kosten volgen de omzet)
11. `folders`
12. `pr_influencers` (klein)
13. `email_sends` (geen kosten)

**Waarschuwing vooraf: dit zijn veel kanalen voor 208 weken.** In de audit van de bestaande demodata gaven 3 kanalen al maar ongeveer 6 waarnemingen per te schatten parameter (de vuistregel is minstens 10). Met 12 kanalen wordt dat nog veel krapper.
Daarom is dit realistisch en tegelijk een echte toets: bij een echte klant moet je ook kiezen welke kanalen je samenvoegt. Dat besluit nemen we bij poort 3 (ontwerp van de dataset). Voor de hand liggende kandidaten om samen te voegen zijn tv + online video, en display + tiktok + pr_influencers.
