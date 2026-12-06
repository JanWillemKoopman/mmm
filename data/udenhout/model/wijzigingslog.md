# Wijzigingslog weekdataset Van den Udenhout

Gemaakt door `scripts/prepare_udenhout.py` uit `data/udenhout/raw/`. Resultaat: 156 weken × 19 kolommen.

- Online: 56 exact dubbele regels verwijderd (maart 2024).
- Online: testcampagne verwijderd (21 regels, € 75.18).
- Online: Google-campagnenamen 2025 (udh-...) en 2023-24 (UDH_...) samengevoegd; 'Facebook Ads' (t/m jun 2024) en 'Meta Ads' (vanaf jul 2024) samen als meta.
- Online: creditnota AutoScout24 (€ -412,50, 4-11-2024) behouden; staat ook op de factuur.
- Google 12-02-2025 udh-search-occasions-generiek: kosten € 41,133.00 -> € 411.33 (komma-fout; impressies/klikken normaal). Februari 2025 sluit daarna exact aan op de factuur (€ 24,895.47).
- Meta 5 t/m 18 aug 2024: geen regels in de export (2 weken). Verschil met de factuur (€ 7,168.68) gelijk verdeeld over die 14 dagen (€ 512.05 per dag). Aanname: de verdeling binnen de campagnes is onbekend; alleen het kanaaltotaal telt.
- Offline: lege cellen = geen campagne -> 0.
- Radio 2024-W43, 2024-W44: planning [6.5, 5.1] -> [6500.0, 5100.0] (bedragen in duizenden ingevuld). Okt+nov 2024 sluiten daarna aan op de factuur (factuur verdeelt weken naar rato van de dagen per maand).
- Leads: testvestiging verwijderd (26 regels, 144 leads).
- Overig: week_start (zondag) verschoven naar de maandag erna, zodat alle bronnen dezelfde weekindeling hebben.
- Overig: leaseprijs_index × 100 in 51 weken (2025 stond op schaal ~1,11 i.p.v. ~111).
- Overig: concurrent_bestedingen 'onbekend' in 3 weken -> lineair tussen buurweken.
- Overig: voorraad_occasions leeg in 4 weken -> lineair tussen buurweken.
- Overig: showroom_actie als aan/uit (1 in 16 weken); labels genegeerd.
- Overig: website_bezoeken weggelaten (mediator).
- Leads: week 2025-06-02 ontbreekt in de CRM-export (exportfout). Gevuld met het gemiddelde van de buurweken (1324 en 1185 -> 1254) plus indicator ontbrekende_leadweek = 1; die indicator vangt het verschil op, zodat deze week de schattingen per kanaal niet beinvloedt.
- Fase 6: trend toegevoegd (rechte lijn 0 -> 1) en kerstperiode (weken die beginnen tussen 15 en 28 december: 6 weken).
- Fase 7: leaseprijs_index, concurrent_bestedingen en voorraad_occasions ook geschaald opgenomen (kolommen *_geschaald: gecentreerd, gedeeld door bereik), omdat pymc-marketing stuurvariabelen niet zelf schaalt.
- Aansluiting: totaal dataset vs. facturen 2023-2025: -0.00% (grootste afwijking per post/jaar: 7.56%). Resterende verschillen komen door weken die over een jaargrens lopen.
