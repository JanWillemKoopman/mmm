# Causale opzet (stap 6 van `/mmm-run`)

*17 december 2026. Bepaalt welke variabelen het model ingaan en welke bewust niet, en waarom.*

## Conclusie

**Het model krijgt 14 mediakanalen en 12 controlevariabelen, plus seizoensgolven.** Alles wat een *gevolg* is van reclame (websitebezoek, afspraken, winkelbezoek, merkzoekopdrachten) blijft eruit. Anders meet het model het effect van de reclame weg. Drie dingen zijn in de data gecorrigeerd voordat het model ze ziet: ontbrekende folderweken, een meetbreuk in de Meta-kosten, en de schaal van de controlevariabelen (zie `data/voorbereiding.md`).

## Het causale plaatje

```
            seizoen, feestdagen, weer, consumentenvertrouwen, prijzen, concurrentie
                    │                                   │
                    ▼                                   ▼
  acties/korting ──► mediaplanning (meer reclame in actieweken) ──► reclame per kanaal
        │                                                             │
        │                     tv ──► merkzoekopdrachten ──► search merk (kosten)
        │                                                             │
        │                     reclame ──► website ──► afspraak / winkelbezoek
        ▼                                                             ▼
   omzet winkel  ◄────────────────────────────────────────────────────┘
   omzet online  ◄── (affiliatekosten = commissie op online omzet: pijl terug!)
```

- **Confounders** (beïnvloeden zowel de reclame als de omzet, dus moeten erin): korting en acties, Black Friday, seizoen, feestdagen en vakanties. Zonder deze variabelen krijgen de kanalen die in actieweken harder lopen (Meta, display, search) het effect van de actie.
- **Mediators** (liggen op de weg van reclame naar omzet, dus moeten eruit): website-sessies, afspraken, winkelbezoek en merkzoekopdrachten.
- **Omgekeerde oorzaak**: de affiliatekosten volgen de omzet. Affiliate blijft als kanaal in het model, omdat Swiss Sense er een getal voor wil, maar de uitkomst is waarschijnlijk te hoog. Dat staat bij de resultaten.

## Wat erin gaat

| Variabele | Rol | Waarom |
|---|---|---|
| 13 betaalde kanalen | Media (met ROAS) | Het onderwerp van het onderzoek |
| `email_sends` | Eigen kanaal (geen ROAS) | Wel effect, geen mediakosten |
| `korting_basis_pct_z`, `extra_korting_pct_z` | Confounder | Acties stuwen omzet én mediaplanning |
| `black_friday_week` | Confounder | Piekweek met extra reclame |
| `feestdag_week`, `schoolvakantie_aandeel`, `salarisweek` | Kalender | Verklaren pieken en dalen die geen reclame zijn |
| `winkels_nl_z` | Distributie | Een nieuwe winkel levert omzet op zonder extra reclame |
| `consumentenvertrouwen_grote_aankopen_z` | Economie | Grote aankopen hangen af van het vertrouwen |
| `prijsindex_woninginrichting_z` | Prijzen | Prijsniveau van meubels in Nederland |
| `temperatuur_gem_z` | Weer | Warm weer houdt mensen uit de winkel |
| `concurrent_mediadruk_z` | Concurrentie | Reclame van concurrenten trekt klanten weg |
| `trend_z` | Trend | Geleidelijke groei van het bedrijf die niets met reclame te maken heeft |
| Seizoen (2 Fourier-paren) | Seizoen | Gladde jaargolf. Bewust maar 2 paren: meer paren concurreren met de media om dezelfde schommelingen, en er is al weinig data per parameter |

## Wat bewust níet erin gaat

| Variabele | Reden |
|---|---|
| `website_sessies`, `afspraken`, `winkelbezoek` | Mediator: gevolg van reclame |
| `merkzoekopdrachten` | Mediator: gevolg van tv en andere reclame |
| `affiliate_omzet` | Deel van de uitkomst zelf |
| `*_platform_omzet` | Toerekening door de platforms zelf; alleen ter vergelijking |
| `kameo_live` | Valt samen met `kameo_media` |
| Bereikkolommen (`tv_grp`, impressies, klikken, oplage) | Het model rekent in euro's. Bereik is gebruikt om de meetbreuk bij Meta te vinden |

## Bekende zwaktes en hoe we ermee omgaan

| Zwakte | Gevolg | Aanpak |
|---|---|---|
| Ongeveer 3,5 waarnemingen per parameter (vuistregel ≥ 10) | De vooraf gekozen verwachtingen (priors) wegen zwaar | Priors uit vakliteratuur, niet uit de waarheid. Rapporteren met intervallen. Seizoen beperkt tot 2 paren |
| Tv en radio lopen samen | Verdeling tussen tv en radio is onzeker | In het rapport ook het gezamenlijke effect tonen |
| Kameo-campagnes en nieuwe winkels starten samen (r = 0,86) | Effect van Kameo onzeker | Kameo-resultaat met een waarschuwing |
| Weinig variatie in winkels, prijzen en vertrouwen | Die effecten komen vooral uit de prior | Niet als bevinding presenteren |
| Eén model-adstock voor alle kanalen (geometrisch, maximaal 16 weken) | Tv en folders kunnen geen vertraagde piek krijgen | Standaard in pymc-marketing; de naijltijd per kanaal wordt wel apart geschat |

## Twee modellen

1. **Winkelmodel**: doel `omzet_winkel`, met de Meta-proef (effect op de winkelomzet) als ijkpunt.
2. **Onlinemodel**: doel `omzet_online`, met dezelfde kanalen en controlevariabelen. De Meta-proef op de online omzet is daar het ijkpunt.

Samen geven ze per kanaal de opbrengst in de winkel, online en in totaal.
