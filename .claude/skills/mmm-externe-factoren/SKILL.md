---
name: mmm-externe-factoren
description: |
  Catalogus van externe factoren en controlekolommen (controls) voor een MMM. Gebruik bij het voorstellen van controls voor een nieuw model, het afwegen welke externe factoren erin moeten, of het begrijpen waarom bepaalde controls belangrijk zijn voor een branche of regio.
---

# Catalogus van externe factoren en controls

## Soorten controls

### Kalendercontrols (altijd bruikbaar)
| Control | Soort | Zo maak je hem |
|---------|------|--------------|
| `is_q4` | Seizoen | `date.dt.quarter == 4` |
| `is_q1` | Seizoen | `date.dt.quarter == 1` |
| `week_of_year` | Seizoen | `date.dt.isocalendar().week` (gebruik liever Fourier bij 52+ weken) |
| `is_holiday` | Gebeurtenis | Library `holidays` voor het land van de target |
| `days_in_month` | Seizoen | `date.dt.days_in_month`: handig bij patronen rond maanden |
| `black_friday_week` | Gebeurtenis | Markeer de week met de laatste vrijdag van november |
| `christmas_week` | Gebeurtenis | Markeer 22 t/m 31 december |

Gebruik `yearly_seasonality=8` (8 Fourier-modes) voor weekdata: die vangen vloeiende patronen over
het jaar. Voeg losse dummy's toe voor scherpe dalen of pieken die de Fourier-termen missen.

### Macro-economische controls
| Control | Wanneer opnemen | Bron |
|---------|----------------|--------|
| Consumentenvertrouwen | Verzekeringen, auto's, dure retail | Nationaal statistiekbureau (CBS) |
| Rente | Verzekeringen, hypotheken, auto's | Gegevens van de centrale bank |
| Werkloosheid | Elke consumentenbranche | Statistiekbureau |
| Brandstof- en energieprijzen | Auto's, logistiek | Gegevens van een energieagentschap |
| Wisselkoersen | Internationale campagnes | Centrale bank of een FX-API |
| Economische groei (bbp) | B2B, grote zakelijke klanten | Statistiekbureau |

### Zoekinteresse (Google Trends)
| Control | Wanneer opnemen |
|---------|----------------|
| Zoekvolume op het merk | Altijd: corrigeert voor organische vraag die niet door media komt |
| Zoekvolume op de categorie | Bij het modelleren van SEM-clicks (als maat voor de bereikbare vraag) |
| Zoekvolume op concurrerende merken | Als concurrentie zichtbaar is in de data |

**Vaste regel**: modelleer je SEM-clicks (reeks C), neem zoekvolume dan op als control, niet als
kanaal. SEM reageert op zoekvraag; SEM-spend opnemen bij het modelleren van zoekvolume is een
cirkelredenering.

### Controls per branche

**Verzekeringen**
- `new_reg_plates`: VK: in maart en september pieken nieuwe registraties de vraag naar autoverzekeringen
- `annual_renewal_period`: de maand waarin polissen worden verlengd (verschilt per verzekeraar)
- `flood_event` / `storm_event`: zwaar weer laat offerteaanvragen voor woonverzekeringen pieken
- `comparison_site_promotion`: acties van vergelijkingssites verschuiven de kanaalmix

**Auto's**
- `model_launch`: weken met de introductie van een nieuw model
- `plate_change_period`: VK maart/september, Duitsland januari, Frankrijk januari-februari
- `fuel_price_spike`: hangt samen met interesse in elektrisch of hybride
- `scrappage_scheme`: periodes met een sloopregeling van de overheid

**Retail / D2C**
- `prime_day`: half juli (Amazon), raakt de concurrentie tussen winkels
- `back_to_school`: augustus–september
- `valentine_week`, `mothers_day_week`, `fathers_day_week`: pieken in cadeauaankopen

**SaaS / Tech**
- `fiscal_year_end`: zakelijke aankopen pieken aan het eind van het boekjaar van de klant
- `product_launch_week`: eigen productlanceringen
- `competitor_outage`: als het zichtbaar is in de data (ongewone pieken in nieuwe klanten)

## Controls-engine

Gebruik `mmm_ai.controls_engine.recommend_controls(spec, audit_findings, base)` om automatisch
voorstellen voor controls te maken. De engine leest `references/controls_catalog.yaml` en filtert op:
1. Branche uit `spec.industry`
2. Regio uit `spec.region`
3. Gevonden trendbreuken uit de audit (voegt vanzelf dummy's voor het breekpunt toe)
4. Sterkte van het seizoen uit een STL-decompositie (voegt een Fourier-advies toe als seasonal_strength > 0.4)

Draai het met het slash-commando: `/mmm-stuurvariabelen-voorstellen`

## Eigen controls toevoegen

Pas na `/mmm-stuurvariabelen-voorstellen` het bestand `mmm-workspace/controls/recommended.json` aan
om controls toe te voegen of weg te halen, en draai daarna opnieuw `/mmm-intakegesprek` om de
geaccepteerde controls in `spec.yaml` te zetten.
