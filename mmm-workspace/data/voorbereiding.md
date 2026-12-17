# Voorbereiding van de modeldata

*Gemaakt met `scripts/voorbereiding_swiss_sense.py`. Bron: `data/demo/swiss_sense_synthetisch.csv`. Resultaat: `mmm-workspace/data/swiss_sense_modeldata.csv`.*

1. **Ontbrekende folderweken ingevuld** met het gemiddelde van de twee weken ervoor en erna. Swiss Sense gaf in de intake aan dat de folders wel liepen; met 0 invullen zou het effect van folders te laag maken.

| Week | Kolom | Was | Wordt |
|---|---|---|---|
| 2024-02-12 | `folders` | leeg | 20.915 |
| 2024-02-19 | `folders` | leeg | 21.374 |
| 2024-10-07 | `folders` | leeg | 30.579 |
| 2024-02-12 | `folders_oplage` | leeg | 362.229 |
| 2024-02-19 | `folders_oplage` | leeg | 374.881 |
| 2024-10-07 | `folders_oplage` | leeg | 520.708 |

2. **Kolom `trend` toegevoegd**: de tijd in jaren sinds de eerste week (0 tot 4). Zo kan het model geleidelijke veranderingen in het bedrijf los zien van de media.

3. **Meetbreuk in de Meta-kosten gecorrigeerd.** De kosten per 1.000 vertoningen van Meta stijgen vanaf de week van 03-06-2024 in één keer ongeveer 11% harder dan bij de andere online kanalen (online video, display, search, shopping). Een breekpuntanalyse op de verhouding tussen die kosten vindt de sprong in die week, met een factor van 1,11. Het bereik verandert niet mee. Navraag bij Swiss Sense (aanname in de rol van de klant): sinds juni 2024 zitten bureaukosten in de Meta-kolom. Vanaf de week van 03-06-2024 is `meta` daarom gedeeld door 1,11, zodat alle kanalen in netto mediakosten staan. Zonder deze correctie zou de ROAS van Meta na juni 2024 ongeveer 10% te laag uitkomen.
   De bedragen van de Meta-proef in de spec (besteding en ingehouden besteding per week) zijn op dezelfde manier gecorrigeerd.

4. **Doorlopende controlevariabelen gestandaardiseerd** (kolommen met `_z`): waarde min het gemiddelde, gedeeld door de standaardafwijking. pymc-marketing schaalt de omzet naar 0–1, maar laat controlevariabelen zoals ze zijn. Een prijsindex rond 100 of een winkelaantal rond 70 maakt het rekenwerk dan instabiel, omdat die bijna niet te onderscheiden zijn van het vaste basisniveau.

| Origineel | In het model | Gemiddelde | Standaardafwijking |
|---|---|---|---|
| `korting_basis_pct` | `korting_basis_pct_z` | 41,68 | 7,60 |
| `extra_korting_pct` | `extra_korting_pct_z` | 3,62 | 4,69 |
| `winkels_nl` | `winkels_nl_z` | 70,86 | 1,54 |
| `consumentenvertrouwen_grote_aankopen` | `consumentenvertrouwen_grote_aankopen_z` | -37,80 | 9,22 |
| `prijsindex_woninginrichting` | `prijsindex_woninginrichting_z` | 101,02 | 2,22 |
| `temperatuur_gem` | `temperatuur_gem_z` | 11,69 | 5,75 |
| `concurrent_mediadruk` | `concurrent_mediadruk_z` | 110,01 | 16,09 |
| `trend` | `trend_z` | 1,99 | 1,16 |

Verder is niets veranderd.

5. **Seizoen per kalendermaand toegevoegd** (`maand_feb` tot en met `maand_dec`): het deel van de week dat in die maand valt. Januari is het referentieniveau. Zo kan het model een grillig seizoenspatroon volgen (pieken in januari, augustus en november) zonder dat een kanaal waarvan het budget met het seizoen meebeweegt dat patroon naar zich toe trekt.
