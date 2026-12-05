# Plan: Marketing Mix Model-webapp met PyMC-Marketing op Modal

> **Status:** plan, nog niets gebouwd
> **Gebaseerd op:** analyse van [Yakoub-ai/agent-mmm](https://github.com/Yakoub-ai/agent-mmm) (commit `3b596ac`, 14 nov 2026)
> **Doel:** gebruikers bouwen in een webapp stap voor stap een betrouwbaar Marketing Mix Model (MMM): een bayesiaanse regressie met PyMC. Het rekenwerk draait in Modal.

---

## 0. Samenvatting

| Onderdeel | Keuze |
|---|---|
| Model | Bayesiaanse regressie met `pymc-marketing` 1.x (gebouwd op PyMC): adstock + verzadiging per kanaal, seizoen, trend, controlevariabelen |
| Rekenkracht | **Modal**: alle Python draait daar, als losse functies die op de achtergrond starten |
| Website | **Vercel** (deze repository), om te bouwen naar Next.js |
| Database, inlog, bestanden | **Supabase**, project **GEO**, met tabellen die beginnen met `website_mmm_` |
| Gebruiksvriendelijkheid | Overgenomen van agent-mmm: één begeleide route in stappen, elke stap sluit af met een *poort*, het systeem stelt alleen vragen die de gebruiker kan beantwoorden, en bij elke bevinding staat wat het betekent |

De belangrijkste les van agent-mmm: **de meeste slechte MMM's zijn geen slechte modellen, maar goede modellen op data die iets anders betekent dan de maker denkt.** De webapp is daarom vooral een begeleide route naar goede invoer. Het model zelf is het kleinste stuk.

---

## 1. Analyse van agent-mmm

### 1.1 Wat het is

agent-mmm is een **plugin voor Claude Code**, geen webapp. Een AI-agent begeleidt de gebruiker in de terminal. Onder de motorkap zit een flinke Python-bibliotheek.

| Onderdeel | Omvang | Wat het doet |
|---|---|---|
| `agents/` | 8 agents | Eén regisseur (`agent-mmm`) en 7 specialisten: data-engineer, onderzoeker, modelbouwer, diagnosticus, verbeteraar, experimentontwerper, rapporteur |
| `commands/` | 22 commando's | `/mmm-run` is de enige ingang die de gebruiker nodig heeft; de rest zijn losse stappen |
| `skills/` | 28 kennisdocumenten | Vakkennis: kanaalrollen, baseline, priors, validatie, budget, rapportage |
| `lib/agent_mmm/` | ~14.000 regels Python | Spec, data-audit, priors, modelbouw, fit, diagnose, budget, grafieken, rapporten |
| `references/` | 3 YAML-catalogi | Standaard-priors per kanaaltype, controlevariabelen, onderzoeksbronnen |
| `tests/` | 467 tests | Zonder MCMC; getoetst op synthetische data met een bekende uitkomst |

Het ondersteunt drie frameworks: pymc-marketing (echt uitvoerbaar), Google Meridian en Meta Robyn (alleen codegeneratie). **Wij gebruiken alleen pymc-marketing.**

### 1.2 De route: 15 stappen met poorten

`/mmm-run` draait steeds dezelfde lus:

1. **Scannen.** Wat is er al, wat is gedaan, wat is verouderd?
2. **Samenvatten** in een paar regels.
3. **Vragen stellen**, een paar tegelijk, de belangrijkste eerst.
4. **De volgende stap uitvoeren.**
5. **De poort vastleggen** (geslaagd, overgeslagen of geblokkeerd) met de reden van de gebruiker, zodat een volgende sessie verder kan waar de vorige stopte.

| # | Stap | Poort (wanneer mag je door?) |
|---|---|---|
| 0 | Beslissing kaderen | Er is een beslissing benoemd, met een datum en een gevolg |
| 1 | Data ontdekken | Elke blokkerende vraag over de ruwe bestanden is beantwoord |
| 2 | Intake en spec | Van elke kolom is de rol afgesproken |
| 3 | Dataset bouwen | ≥99% van de uitgaven is aan een kanaal gekoppeld; afgestemd met financiën |
| 4 | Audit | Geen blokkerende fouten; het kwaliteitsniveau is geaccepteerd |
| 5 | Onderzoek | Bronnen genoemd, met hoe sterk ze zijn |
| 6 | Causale specificatie | Elke variabele heeft een verantwoorde rol; geen mediatoren als controle |
| 7 | Priors + priorcheck | Gesimuleerde uitkomsten zijn fysiek mogelijk |
| 8 | Fitten | De sampler is klaar en de resultaten zijn weggeschreven |
| 9 | Diagnose | Convergentie schoon, baseline gezond. Bij de eerste fout stoppen |
| 10 | Valideren en vergelijken | Resultaten buiten de trainingsperiode bekend, ook de slechte |
| 11 | Verbeteren | De score verbetert niet meer, of het aantal pogingen is op |
| 12 | Interpreteren en budget | Bij elk getal staat de onzekerheid; de gebruiker heeft een *ladder* gezien, niet één "optimaal" plan |
| 13 | Experimentenplan | Minstens één haalbare test met genoeg onderscheidend vermogen |
| 14 | Opleveren | Rapporten per doelgroep; elke actie heeft een eigenaar en een datum |

Als een stap mislukt, ga je **terug**, niet door:

| Probleem | Terug naar |
|---|---|
| Audit blokkeert op datakwaliteit | Data (stap 1 of 3) |
| Priorcheck geeft onmogelijke uitkomsten | Priors (7), daarna specificatie (6) |
| Divergenties, hoge r-hat | Specificatie (6): de kanalen zijn niet te onderscheiden, het ligt niet aan de sampler |
| Negatieve of te kleine baseline | Specificatie (6): meestal een ontbrekende controlevariabele of een mediator |
| Past goed, voorspelt slecht | Specificatie (6): te veel gecorreleerde kanalen |
| Eén kanaal krijgt een onwaarschijnlijk groot aandeel | Specificatie (6): kanalen samenvoegen en één eerlijk getal rapporteren |
| Posterior wijkt nauwelijks af van de prior | Experimenten (13): de data kan dit niet beantwoorden |

### 1.3 Wat het gebruiksvriendelijk maakt, en hoe wij dat overnemen

| # | Principe in agent-mmm | Zo doen wij het in de webapp |
|---|---|---|
| 1 | **Eén ingang** (`/mmm-run`) | Een projectpagina met een *stappenbalk*. De knop "Verder" brengt je altijd naar de juiste volgende stap |
| 2 | **Verder waar je was**, via `progress.json` | De status per stap staat in Supabase (`website_mmm_stappen`) |
| 3 | **Verouderd**: een poort gaat weer open als de invoer verandert | Elke stap bewaart een vingerafdruk van zijn invoer. Upload je nieuwe data, dan krijgen de stappen erna het label "verouderd" |
| 4 | **Nooit gokken** wat alleen de gebruiker weet | Het systeem stelt een voorstel op, de gebruiker bevestigt. Openstaande blokkerende vragen houden de poort dicht |
| 5 | **Snelle intake** (5 vragen) naast de volledige (39 vragen) | Twee routes: "Snel starten" en "Uitgebreid". Je kunt later altijd aanvullen |
| 6 | **Kolommen automatisch herkennen** (datum, doel, uitgaven) | Na het uploaden staan de kolommen al ingevuld; de gebruiker controleert alleen |
| 7 | **Rollen via vier ja/nee-vragen** (zie 4.3) | Per kolom een kaartje met vier vragen; de rol volgt daaruit |
| 8 | **"Wat betekent 1 verkoop?"** stuurt de hele rapportage (ROAS of CPA) | Eén vraag bij de intake; bepaalt alle labels en eenheden |
| 9 | **Elke bevinding noemt het gevolg** ("waarom dit ertoe doet") | Elke melding heeft een *wat*, een *waarom* en een *terug naar stap X* |
| 10 | **Priors in begrijpelijke eenheden**: halfwaardetijd in weken, ROI-bandbreedte | Schuifjes in weken en in "per € 1 uitgaven". De wiskunde zit erachter |
| 11 | **Priorcheck vóór het fitten** | Grafiek: "dit verwacht het model vóórdat het je data ziet", naast je echte omzet |
| 12 | **Sampler-profielen** (smoke, quick, cv, final) | Drie knoppen: *Snel proberen*, *Testen*, *Definitief* |
| 13 | **Diagnose stopt bij de eerste fout** | Stoplicht per controle; bij rood zie je waarom de rest nog niet te lezen is |
| 14 | **Een budgetladder in plaats van één optimum** | Kleine, middelgrote en grote verschuivingen, telkens met onzekerheid en de kans dat het beter is dan nu |
| 15 | **Rapporten per doelgroep** (CMO, CFO, Marketing Ops, Data Science) | Drie rapportweergaven: Directie, Financiën, Specialist |

### 1.4 Wat we bewust níet overnemen (eerste versies)

- **Meridian en Robyn.** Jij kiest voor PyMC. Eén framework houdt het eenvoudig.
- **De vorm van een Claude Code-plugin.** Wij bouwen een webapp. Een AI-assistent is een optie voor fase 3.
- **Ruwe exports uit meerdere bronnen** (campagnenamen koppelen aan kanalen, afstemmen met financiën). We beginnen met **één opgeschoonde CSV**, met per week één rij. Dat dekt de "snelle intake" van agent-mmm.
- **Geo-panels** (data per regio). Komt in fase 3.
- **De onderzoeksagent** (zoekt op het web naar benchmarks). Wij gebruiken een vaste, onderbouwde prior-catalogus.

### 1.5 Code hergebruiken of niet?

Wat er speelt:

- **Er staat geen LICENSE-bestand in de repository.** `pyproject.toml` noemt wel "MIT", maar zonder licentietekst en copyright-regel. Vraag de auteur om bevestiging voordat je code overneemt.
- **De bibliotheek installeert niet goed als pakket.** `prior_engine.py` en `controls_engine.py` lezen hun catalogus via `Path(__file__).parent.parent.parent / "references"`. Die map zit niet in het pakket, dus na `pip install` kan de prior-engine zijn catalogus niet vinden.
- **De bibliotheek schrijft naar een map op schijf** (`mmm-workspace/`). Dat past wel in Modal (een Volume), maar al onze status hoort in Supabase.
- Het is versie 0.4 van één auteur.

**Advies:** schrijf een eigen, kleine pipeline direct op `pymc-marketing`. Neem uit agent-mmm de **ideeën, drempelwaarden en volgorde** over; die staan in dit plan. Krijg je bevestiging van de licentie, dan kun je losse modules overnemen met bronvermelding, zoals de data-audit en de budgetladder.

---

## 2. Architectuur

```mermaid
flowchart LR
    U[Gebruiker in browser] --> V[Vercel<br/>Next.js-website]
    U <-->|inloggen, data lezen,<br/>live voortgang| S[(Supabase GEO<br/>tabellen website_mmm_*<br/>bucket website-mmm-bestanden)]
    V -->|API-route: start taak| M[Modal<br/>web-endpoint]
    M -->|spawn| F1[profileer / audit / priors]
    M -->|spawn| F2[fit_model<br/>8 CPU, tot 3 uur]
    M -->|spawn| F3[diagnose / budget / rapport]
    F1 & F2 & F3 -->|status + resultaten<br/>met service-sleutel| S
    F2 <-->|model.nc| VOL[(Modal Volume<br/>website-mmm-modellen)]
```

**Waarom zo:**

- **Fitten duurt minuten tot uren**, en een Vercel-functie mag maar kort draaien. Vercel *start* daarom alleen een taak en krijgt direct een taak-ID terug. Het werk zelf draait in Modal.
- **Modal rekent per seconde** en schaalt naar nul. Je betaalt alleen als er gefit wordt.
- **De voortgang loopt via Supabase.** Modal schrijft de status naar `website_mmm_taken`. De browser volgt die rij live via Supabase Realtime, of vraagt hem elke paar seconden op. Daardoor hoeft niemand op Modal te wachten.
- **Grote modelbestanden** (`model.nc`, de volledige posterior) staan in een **Modal Volume**. Supabase op het gratis plan staat maar 50 MB per upload toe. Naar Supabase Storage gaan alleen kleine bestanden: de upload, `results.json`, grafieken en rapporten.

**Taakverdeling:**

| Onderdeel | Doet | Doet níet |
|---|---|---|
| Browser | Formulieren, stappenbalk, grafieken, live voortgang | Rekenen; geheimen kennen |
| Vercel (server) | Sessie controleren, taak starten bij Modal | Python, lange taken |
| Modal | Alle Python: profileren, audit, priors, fitten, diagnose, budget, rapport | Gebruikers beheren |
| Supabase | Inloggen, projectgegevens, status, resultaten, bestanden | Rekenen |

---

## 3. Het model: bayesiaanse regressie met PyMC

### 3.1 In gewone taal

Per week voorspelt het model de omzet (of het aantal leads, polissen enzovoort):

```
omzet(week) = basis
            + trend
            + seizoen (Fourier-termen voor het jaarpatroon)
            + Σ per kanaal: effect × verzadiging( naijleffect( uitgaven ) )
            + Σ per controlevariabele: coëfficiënt × waarde
            + ruis (Student-t, zodat uitschieters minder zwaar wegen)
```

- **Naijleffect (adstock):** reclame van deze week werkt volgende week nog door. Dat beschrijven we met de *halfwaardetijd*: na hoeveel weken is de helft van het effect weg? De wiskunde gebruikt `alpha = 0.5 ** (1 / halfwaardetijd)`.
- **Verzadiging:** de eerste euro werkt beter dan de miljoenste. Logistische verzadiging: `f(x) = 1 − exp(−lam · x)` op geschaalde uitgaven.
- **Bayesiaans** betekent: we beginnen met een redelijke verwachting (de *prior*), de data stuurt die bij, en we krijgen een *verdeling* terug in plaats van één getal. Daarmee hoort bij elke ROAS een bandbreedte, en dat is precies wat stakeholders moeten zien.

### 3.2 Werkwijze per fit (volgorde uit agent-mmm)

1. **Priorcheck.** Simuleer uitkomsten met alleen de priors. Liggen die ver buiten wat mogelijk is (media verklaart 300% van de omzet), pas dan eerst de priors aan.
2. **Kalibreren** met experimenten, als die er zijn (fase 2). Liftmetingen worden onderdeel van het model zelf.
3. **Fitten** met NUTS. Overweeg de sampler `nutpie`; die is vaak een stuk sneller dan de standaard en is te testen in fase 1.
4. **Posterior predictive.** `pymc-marketing` rekent op geschaalde data. **Schaal eerst terug** en bereken dan pas de scores.
5. **Scores per trekking** (R², MAPE), niet op het gemiddelde. Het gemiddelde vlakt ruis weg en flatteert het model.
6. **Herkomst vastleggen:** vingerafdruk van de data, versie van de spec, softwareversies en seed. Een run die niemand kan herhalen is een anekdote.

### 3.3 Codeschets (pymc-marketing 1.x)

> Versie 1.0 brak met eerdere versies. Dit volgt de aantekeningen in agent-mmm (augustus 2026); **controleer het bij het bouwen tegen de actuele documentatie.**
> - `from pymc_marketing.mmm import MMM`. De oude klasse bestaat niet meer.
> - `idata` is een `xarray.DataTree`.
> - `dims` is een tuple.
> - Opslaan vraagt `h5netcdf`.

```python
import pandas as pd
from pymc_marketing.mmm import MMM, GeometricAdstock, LogisticSaturation
from pymc_extras.prior import Prior

df = pd.read_csv(pad, parse_dates=["datum"])
kanalen   = ["uitgaven_google", "uitgaven_meta", "uitgaven_tv"]
controles = ["prijsindex", "feestdag"]

X = df[["datum"] + kanalen + controles]
y = df["omzet"].rename("omzet")          # naam MOET gelijk zijn aan target_column

model_config = {
    # komt uit stap 5 (priors), afgeleid uit halfwaardetijden en ROI-bandbreedtes
    "adstock_alpha":  Prior("Beta", alpha=[...], beta=[...], dims="channel"),
    "saturation_lam": Prior("Gamma", alpha=[...], beta=[...], dims="channel"),
    "saturation_beta": Prior("HalfNormal", sigma=[...], dims="channel"),
}

mmm = MMM(
    date_column="datum",
    channel_columns=kanalen,
    control_columns=controles,
    target_column="omzet",
    adstock=GeometricAdstock(l_max=8),
    saturation=LogisticSaturation(),
    yearly_seasonality=2,
    model_config=model_config,
)

mmm.build_model(X, y)
prior = mmm.sample_prior_predictive(X=X, y=y, samples=500)        # 1. priorcheck
mmm.fit(X, y, draws=2000, tune=3000, chains=4,
        target_accept=0.95, random_seed=42)                        # 3. fitten
mmm.sample_posterior_predictive(X, extend_idata=True)              # 4. terugschalen vóór scoren
mmm.save("/modellen/<project>/<run>/model.nc")
```

### 3.4 Drempelwaarden (overgenomen uit agent-mmm)

| Controle | Groen | Oranje | Rood / blokkeert |
|---|---|---|---|
| Aantal weken data | ≥ 104 | 52–103 (bredere intervallen) | < 52 |
| Kanaal vaak nul | | > 30% van de weken | |
| Uitgaven nauwelijks variabel (CV) | | < 0,15 (effect niet te schatten) | |
| Samenhang tussen kanalen (VIF) | < 5 | 5–10 | > 10 |
| Correlatie tussen twee kanalen | | > 0,8 | |
| Waarnemingen per parameter | ≥ 10 | | < 10 |
| r-hat | ≤ 1,01 | 1,01–1,05 | > 1,05 |
| ESS (bulk) | ≥ 400 | | < 400 |
| Divergenties | 0 | | > 0 |
| BFMI | ≥ 0,2 | | < 0,2 |
| Aandeel baseline | 30–95% | | buiten 30–95% |
| Totaal aandeel media | | > 60% | |
| Eén kanaal | | | > 70% van de media-bijdrage |
| Verschil training/holdout | | > 0,20 (overfit) | |
| Prior → posterior versmalling | ≥ 20% | < 20% (data leert hier weinig) | |

---

## 4. De gebruikersroute: 11 stappen

Elke stap heeft hetzelfde patroon op het scherm: **wat we gaan doen → wat jij beslist → wat het systeem vond → poort**.

### Stap 0 — Beslissing
- **Jij:** welke beslissing ondersteunt dit model, vóór welke datum, en wat doe je anders als de uitkomst anders is? Bedrijfsnaam, branche, markt.
- **Waarom:** dit bepaalt hoe precies het model moet zijn, en of een MMM wel het juiste middel is.
- **Poort:** een beslissing met een datum en een gevolg.

### Stap 1 — Data uploaden
- **Jij:** upload één CSV met één rij per week. Daarna één vraag: *"Wat betekent 1 eenheid in je doelkolom?"* (€ 1 omzet, 1 lead, 1 polis …). Daaruit volgt of we ROAS of CPA rapporteren.
- **Systeem (Modal `profileer_dataset`):** herkent de datumkolom, het datumformaat, de granulariteit, de doelkolom en de kolommen die op uitgaven lijken. Meldt ontbrekende weken, dubbele rijen en bedragen die als tekst zijn opgeslagen.
- **Poort:** de datum- en doelkolom zijn bevestigd; er staan geen blokkerende vragen open.

### Stap 2 — Kolommen en rollen
Per kolom vier ja/nee-vragen, zoals in agent-mmm:

| Vraag | Nee → |
|---|---|
| 1. Hebben we hiervoor een mediapartij betaald? | organische media of hefboom |
| 2. Is het blootstelling aan reclame? | hefboom (bijv. prijs) of controle |
| 3. Kunnen we volgend kwartaal kiezen hoeveel we inkopen? | controle (niet in het budgetadvies) |
| 4. Wordt het zelf veroorzaakt door marketing? (bezoeken, merkzoekopdrachten, leads) | Ja → **niet opnemen**: het is een mediator en wist het effect dat je wilt meten |

Rollen: `betaalde_media`, `organische_media` (wel naijleffect, geen ROAS), `niet_media_hefboom` (prijs, promo: geen naijleffect, vaak een vast teken), `controle`, `negeren`.
- **Poort:** elke kolom heeft een rol. Een organisch kanaal met een ROAS, of een prijsindex met adstock, is een denkfout die geen enkele diagnose later vindt.

### Stap 3 — Data-audit
- **Systeem (Modal `audit_dataset`):** zes groepen controles: *contract* (kolommen aanwezig), *vorm* (lengte, gaten), *integriteit* (negatieven, uitschieters), *te onderscheiden* (VIF, correlatie), *signaal* (variatie, seizoen) en *betekenis* (rollen kloppen). Daaruit volgt een **kwaliteitsniveau** en een lijst met verbeterpunten (*nu oplossen* en *volgende keer beter verzamelen*).
- **Jij:** accepteer het kwaliteitsniveau, of los de kritieke punten op en upload opnieuw.
- **Poort:** geen blokkerende fouten; de kritieke punten zijn opgelost of bewust geaccepteerd.

### Stap 4 — Controlevariabelen
- **Systeem:** stelt voor wat erbij hoort: feestdagen van het land, prijs, promoties, distributie, concurrentie. En waarschuwt voor mediatoren.
- **Poort:** van elke variabele is de rol verantwoord; er staan geen mediatoren tussen de controles.

### Stap 5 — Verwachtingen (priors) en priorcheck
- **Systeem (Modal `stel_priors_voor`):** kiest per kanaal standaardwaarden uit de catalogus, bijvoorbeeld merkzoekwoorden met een halfwaardetijd van ongeveer 0,3 week en tv met een langere. Maakt de verwachtingen **breder** als de data weinig zegt: veel weken op nul, vlakke uitgaven, korte historie.
- **Jij:** schuifjes per kanaal voor de *halfwaardetijd in weken* en de *ROI-bandbreedte*. Optioneel: welk deel van de omzet komt volgens jou ruwweg uit media (bijv. 20–30%)?
- **Systeem (Modal `priorcheck`):** grafiek van de gesimuleerde omzet naast je echte omzet, plus het mediadeel dat de priors impliceren.
- **Poort:** de gesimuleerde uitkomsten zijn mogelijk.

### Stap 6 — Model fitten
- **Jij:** kies *Snel proberen* (~200 trekkingen, 2 ketens), *Testen* (500 / 4) of *Definitief* (2000 / 4). Standaard houden we de laatste 13 weken apart als holdout.
- **Systeem (Modal `fit_model`):** draait op de achtergrond. De voortgangsbalk toont *bezig met priorcheck → samplen → voorspellen → opslaan*. Je mag de pagina sluiten.
- **Poort:** de sampler is klaar en de resultaten zijn opgeslagen.

### Stap 7 — Diagnose
- **Systeem (Modal `diagnoseer_model`):** in deze volgorde: convergentie → fit → generalisatie (holdout) → baseline → leren (versmalling van prior naar posterior) → plausibiliteit. Stoplicht per controle, met de drempels uit 3.4.
- **Bij rood:** "Dit betekent … Ga terug naar stap X", volgens de terugtabel in 1.2.
- **Poort:** convergentie schoon en een gezonde baseline. Bij een *Snel*-run zie je alleen een voorlopig oordeel.

### Stap 8 — Resultaten
- **Bijdrage per kanaal** met een 90%-interval, als staafgrafiek en in de tijd (decompositie).
- **ROAS of CPA** per kanaal, gemiddeld én marginaal (wat levert de volgende euro op?).
- **Responscurves**, met een duidelijke markering waar de data ophoudt: buiten 1,5× de huidige uitgaven is het extrapolatie.
- **Halfwaardetijd** per kanaal, zoals het model die heeft geleerd.
- **Poort:** bij elk getal staat zijn onzekerheid.

### Stap 9 — Budgetscenario's (vangrail-ladder)
- Totaal budget op −20%, −10%, gelijk, +10% en +20%.
- Per budget vier niveaus van ambitie: **klein (±10%)**, **middel (±25%)**, **groot (±50%)** en **agressief (0–2×, extrapoleert)**.
- Elk voorstel is doorgerekend over alle posterior-trekkingen: verwachte winst, 90%-interval en de **kans dat het beter is dan nu**.
- **Advies:** het grootste niveau dat (1) minstens 80% kans heeft om beter te zijn, (2) niet extrapoleert en (3) nog minstens 25% extra winst oplevert ten opzichte van het niveau eronder. De reden staat erbij.
- **Poort:** de gebruiker heeft de ladder gezien, niet één "optimaal" plan.

### Stap 10 — Rapport
- Drie weergaven: **Directie** (verhaal, top-3-aanbevelingen), **Financiën** (ROAS met intervallen, budgeteffect), **Specialist** (diagnose, priors, modelkeuzes).
- Export: interactieve HTML (Plotly, zonder externe CDN), PNG-grafieken en een samenvatting in Markdown.
- **Poort:** elke actie heeft een eigenaar en een datum.

---

## 5. Modal-opzet

### 5.1 Projectstructuur (nieuwe map in deze repository)

```
modal_mmm/
  app.py              # Modal-app, image, secrets, volume, web-endpoint
  taken.py            # één functie per taak (tabel 5.3)
  mmm/
    spec.py           # Pydantic-model van de projectspec (naar agent-mmm, vereenvoudigd)
    profiel.py        # kolommen herkennen, granulariteit, eerste vragen
    audit.py          # zes controlegroepen + kwaliteitsniveau
    priors.py         # catalogus → model_config; verbreden bij zwakke data
    model.py          # spec → pymc-marketing MMM
    fit.py            # priorcheck → fit → posterior → scores → opslaan
    diagnose.py       # stoplichten + "terug naar stap"
    budget.py         # vangrail-ladder
    rapport.py        # Plotly-HTML, PNG's, Markdown
    supabase_io.py    # lezen/schrijven van website_mmm_*-tabellen en storage
  catalogus/
    priors.yaml       # standaard per kanaaltype (zoek, social, display, tv, ooh, …)
  tests/
    data/synthetisch_wekelijks.csv   # met bekende "echte" effecten
```

### 5.2 Image, secrets en volume

```python
import modal

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(
        "pymc-marketing>=1.1,<2", "pymc-extras", "arviz", "h5netcdf",
        "nutpie",                       # snellere sampler, uittesten in fase 1
        "pandas", "pyarrow", "pydantic>=2", "pyyaml", "holidays", "statsmodels",
        "plotly", "matplotlib", "supabase", "fastapi[standard]",
    )
    .add_local_python_source("mmm")
)

app = modal.App("website-mmm", image=image)
supabase_secret = modal.Secret.from_name("website-mmm-supabase")   # SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY
api_secret      = modal.Secret.from_name("website-mmm-api")        # MMM_API_TOKEN (gedeeld met Vercel)
modellen        = modal.Volume.from_name("website-mmm-modellen", create_if_missing=True)
```

> Pin bij het bouwen exacte versies (lock-bestand). Een MMM dat na een update andere getallen geeft, ondermijnt het vertrouwen.

### 5.3 Functies

| Functie | CPU / geheugen | Max. tijd | Invoer | Schrijft naar Supabase |
|---|---|---|---|---|
| `api` (web-endpoint) | 0,25 / 512 MB | 30 s | taakverzoek | `website_mmm_taken` (nieuw) |
| `profileer_dataset` | 1 / 2 GB | 5 min | dataset-ID | `website_mmm_datasets`, `website_mmm_vragen` |
| `audit_dataset` | 1 / 4 GB | 10 min | spec-ID | `website_mmm_bevindingen` |
| `stel_priors_voor` | 1 / 2 GB | 5 min | spec-ID | `website_mmm_variabelen` (standaardwaarden) |
| `priorcheck` | 2 / 4 GB | 15 min | spec-ID | `website_mmm_bevindingen`, grafiek in storage |
| `fit_model` | 8 / 16 GB | 3 uur | spec-ID + profiel | `website_mmm_modelruns`, `website_mmm_kanaalresultaten`; `model.nc` → Volume |
| `diagnoseer_model` | 2 / 8 GB | 20 min | modelrun-ID | `website_mmm_bevindingen`, run-scores |
| `maak_budgetscenarios` | 2 / 8 GB | 20 min | modelrun-ID + budgetten | `website_mmm_budgetplannen` |
| `maak_rapport` | 1 / 4 GB | 10 min | modelrun-ID + doelgroep | `website_mmm_rapporten`, HTML/PNG in storage |

Elke functie werkt op dezelfde manier:
1. Zet de taak op `bezig`.
2. Werk de voortgang bij per fase.
3. Schrijf de resultaten weg.
4. Zet de taak op `klaar`, of op `mislukt` met een **begrijpelijke** foutmelding.

### 5.4 Een taak starten (asynchroon)

```python
from fastapi import Header, HTTPException

@app.function(secrets=[api_secret, supabase_secret])
@modal.fastapi_endpoint(method="POST")
def api(verzoek: dict, authorization: str = Header(None)):
    if authorization != f"Bearer {os.environ['MMM_API_TOKEN']}":
        raise HTTPException(401)
    # 1. controleer dat verzoek["gebruiker_id"] eigenaar is van verzoek["project_id"]
    # 2. maak een rij in website_mmm_taken (status 'wachtrij')
    # 3. start de juiste functie zonder te wachten:
    call = TAKEN[verzoek["soort"]].spawn(taak_id=taak_id, **verzoek["invoer"])
    # 4. bewaar call.object_id in taak_modal_call_id (om te kunnen annuleren)
    return {"taak_id": taak_id}
```

> Namen als `fastapi_endpoint`, `spawn` en `add_local_python_source` zijn de huidige Modal-API zoals ik die ken. Controleer ze bij de bouw tegen de Modal-documentatie. Als alternatief voor het gedeelde token biedt Modal *proxy auth* op web-endpoints.

### 5.5 Kosten in de hand houden
- Per gebruiker maximaal één `fit_model` tegelijk, plus een daglimiet. Dat controleert het `api`-endpoint.
- *Snel* en *Testen* zijn standaard; *Definitief* pas na een groene diagnose van een testrun.
- Stel in het Modal-dashboard een budgetlimiet in voor het workspace.
- Meet in fase 1 wat een fit echt kost en kost aan tijd, en zet die getallen in dit document.

---

## 6. Supabase-opzet (project GEO)

### 6.1 Naamgeving

- **Tabellen:** `website_mmm_<naam>`. Herkenbaar als "website" en als "MMM", los van de ORBIT-tabellen in GEO.
- **Kolommen:** het onderwerp van de tabel in het enkelvoud als voorvoegsel, bijv. `project_naam`, `taak_status`. Verwijzingen heten `<onderwerp>_<andere tabel>_id`, bijv. `dataset_project_id`.
- **Beschrijvingen:** bij elke tabel en kolom een `comment on`, beginnend met `WEBSITE-MMM:`.
- **Bucket:** `website-mmm-bestanden`. Volume in Modal: `website-mmm-modellen`.

### 6.2 Tabellen

| Tabel | Belangrijkste kolommen | Doel |
|---|---|---|
| `website_mmm_projecten` | `project_id`, `project_eigenaar_id`, `project_naam`, `project_bedrijf`, `project_branche`, `project_regio`, `project_beslissing`, `project_beslisdatum`, `project_doeleenheid_soort` (geld/acquisitie/volume), `project_doeleenheid_label`, `project_valuta`, `project_aangemaakt_op` | Eén MMM-project |
| `website_mmm_datasets` | `dataset_id`, `dataset_project_id`, `dataset_bestandspad`, `dataset_bestandsnaam`, `dataset_aantal_rijen`, `dataset_kolomprofiel` (jsonb), `dataset_datumkolom`, `dataset_doelkolom`, `dataset_granulariteit`, `dataset_startdatum`, `dataset_einddatum`, `dataset_vingerafdruk`, `dataset_actief` | Geüploade data en het profiel ervan |
| `website_mmm_variabelen` | `variabele_id`, `variabele_project_id`, `variabele_kolom`, `variabele_label`, `variabele_rol`, `variabele_kanaaltype`, `variabele_altijd_aan`, `variabele_verwacht_teken`, `variabele_halfwaardetijd_weken`, `variabele_roi_laag`, `variabele_roi_hoog`, `variabele_toelichting` | Elke kolom met zijn rol en verwachtingen (kanalen, hefbomen en controles samen: de **rol** bepaalt alles) |
| `website_mmm_vragen` | `vraag_id`, `vraag_project_id`, `vraag_stap`, `vraag_onderwerp`, `vraag_tekst`, `vraag_waarom`, `vraag_blokkerend`, `vraag_antwoord`, `vraag_beantwoord_op` | Vragen die alleen de gebruiker kan beantwoorden |
| `website_mmm_stappen` | `stap_id`, `stap_project_id`, `stap_nummer`, `stap_status` (open/geslaagd/overgeslagen/geblokkeerd/verouderd), `stap_reden`, `stap_invoer_vingerafdruk`, `stap_vastgelegd_door`, `stap_vastgelegd_op` | De poorten; "verder waar je was" |
| `website_mmm_specs` | `spec_id`, `spec_project_id`, `spec_versie`, `spec_inhoud` (jsonb), `spec_vingerafdruk`, `spec_aangemaakt_op` | Bevroren momentopname die naar Modal gaat |
| `website_mmm_taken` | `taak_id`, `taak_project_id`, `taak_spec_id`, `taak_soort`, `taak_status` (wachtrij/bezig/klaar/mislukt/geannuleerd), `taak_modal_call_id`, `taak_sampler_profiel`, `taak_voortgang_procent`, `taak_fase`, `taak_foutmelding`, `taak_gestart_op`, `taak_klaar_op` | Achtergrondtaken; Realtime staat aan |
| `website_mmm_bevindingen` | `bevinding_id`, `bevinding_taak_id`, `bevinding_stap`, `bevinding_ernst` (fout/waarschuwing/info), `bevinding_groep`, `bevinding_tekst`, `bevinding_gevolg`, `bevinding_terug_naar_stap`, `bevinding_geaccepteerd` | Audit, priorcheck en diagnose: *wat*, *waarom*, *waarheen* |
| `website_mmm_modelruns` | `modelrun_id`, `modelrun_project_id`, `modelrun_spec_id`, `modelrun_dataset_vingerafdruk`, `modelrun_sampler` (jsonb), `modelrun_softwareversies` (jsonb), `modelrun_volume_pad`, `modelrun_resultaten_pad`, `modelrun_r2_training`, `modelrun_mape_holdout`, `modelrun_max_rhat`, `modelrun_divergenties`, `modelrun_aangemaakt_op` | Eén gefit model, met herkomst |
| `website_mmm_kanaalresultaten` | `kanaalresultaat_id`, `kanaalresultaat_modelrun_id`, `kanaalresultaat_variabele_id`, `kanaalresultaat_uitgaven_totaal`, `kanaalresultaat_bijdrage_mediaan`/`_p5`/`_p95`, `kanaalresultaat_roas_mediaan`/`_p5`/`_p95`, `kanaalresultaat_marginale_roas_mediaan`, `kanaalresultaat_halfwaardetijd_mediaan` | Resultaten per kanaal, altijd met interval |
| `website_mmm_budgetplannen` | `budgetplan_id`, `budgetplan_modelrun_id`, `budgetplan_budgetfactor`, `budgetplan_vangrail`, `budgetplan_verdeling` (jsonb), `budgetplan_winst_mediaan`/`_p5`/`_p95`, `budgetplan_kans_beter`, `budgetplan_aanbevolen`, `budgetplan_reden` | De ladder |
| `website_mmm_rapporten` | `rapport_id`, `rapport_modelrun_id`, `rapport_doelgroep`, `rapport_pad`, `rapport_aangemaakt_op` | Gegenereerde rapporten |
| `website_mmm_experimenten` *(fase 2)* | `experiment_id`, `experiment_project_id`, `experiment_variabele_id`, `experiment_ontwerp`, `experiment_start`, `experiment_eind`, `experiment_basis_uitgaven`, `experiment_extra_uitgaven`, `experiment_gemeten_lift`, `experiment_lift_standaardfout`, `experiment_bron` | Liftmetingen voor kalibratie |

### 6.3 Beveiliging (RLS)
- RLS staat aan op **elke** tabel.
- De gebruiker leest en schrijft alleen rijen van projecten waar `project_eigenaar_id = auth.uid()`.
- **Alleen Modal** schrijft naar taken, bevindingen, modelruns, resultaten, budgetplannen en rapporten. Dat gaat met de service-sleutel, die alleen in een Modal Secret staat. De browser mag die rijen alleen *lezen*.
- De storage-bucket is **privé**, met paden `<project_id>/uploads/…` en `<project_id>/runs/<modelrun_id>/…`. Downloaden kan alleen via een tijdelijke ondertekende URL.

### 6.4 Wat ik in GEO heb gecontroleerd
- De database is **186 MB**. Het gratis plan geeft 500 MB; MMM-tabellen met samenvattingen blijven klein, zolang ruwe posteriors in het Modal Volume staan.
- Er zijn **0 storage-buckets**; `website-mmm-bestanden` wordt de eerste.
- **Geen** van de 130 bestaande ORBIT-policies geeft elke ingelogde gebruiker leestoegang tot alles. Alleen de testtabel `website_testpagina` is open, en dat is bewust zo. Er staan geen triggers op `auth.users`.
- **Let op, gedeelde inlog:** gebruikers van de website komen in dezelfde `auth.users` als die van ORBIT. Met de huidige policies zien ze geen ORBIT-data, maar een account werkt technisch in beide apps. Zie de open beslissingen in hoofdstuk 11.

---

## 7. Website (Vercel)

- **Overstappen van de losse `index.html` naar Next.js** (App Router), in deze repository. Vercel herkent dat automatisch.
- **Pagina's:**
  - `/` (uitleg)
  - `/inloggen`
  - `/projecten`
  - `/projecten/[id]` (de stappenbalk; elke stap een eigen onderdeel)
  - `/projecten/[id]/resultaten`
  - `/projecten/[id]/rapport/[doelgroep]`
- **API-routes (server):** `POST /api/taken` controleert de Supabase-sessie, roept het Modal-endpoint aan met het geheime token en geeft het `taak_id` terug.
- **Omgevingsvariabelen in Vercel:**
  - Bestaand: `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`. Voor gebruik in de browser zijn ze in Next.js ook nodig als `NEXT_PUBLIC_SUPABASE_URL` en `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`.
  - Nieuw: `MODAL_MMM_ENDPOINT_URL` en `MODAL_MMM_API_TOKEN` (type *sensitive*, alleen server).
  - **Nooit** de Supabase-service-sleutel in Vercel of in de browser.
- **Grafieken:** Plotly in de browser, gevoed met `results.json` uit storage, zodat ze interactief zijn.
- **Productiebranch:** maak eerst een `main`-branch en zet Vercel daarop (staat nog open).

---

## 8. Testen

Naar het voorbeeld van agent-mmm: **snel testen zonder MCMC, en één trage test met echte sampling.**

| Soort | Wat | Waar |
|---|---|---|
| Eenheidstests | Profiel, audit, priors, rollen, budgetladder, schaling | Lokaal / CI, zonder PyMC-sampling |
| Grondwaarheidstest | Synthetische dataset met **bekende** halfwaardetijden en ROAS: valt de echte waarde binnen het 90%-interval? | Modal, profiel *Testen* |
| Rommelige data | Datums met dag eerst, bedragen als tekst, dubbele rijen, ontbrekende weken, maand- en weekdata door elkaar | Lokaal |
| Rooktest | Volledige route met profiel *Snel* op voorbeelddata | Modal, bij elke deploy |
| RLS-test | Gebruiker B ziet niets van gebruiker A; de browser kan geen resultaten schrijven | Supabase |

---

## 9. Fasering

### Fase 0 — Fundament
- Next.js-website met inloggen via Supabase.
- `website_mmm_*`-tabellen met RLS, bucket en Realtime op `website_mmm_taken`.
- Modal-app met één testfunctie die een taak van *wachtrij* via *bezig* naar *klaar* zet.

**Klaar als:** een ingelogde gebruiker op een knop klikt en een balk live van 0 naar 100% ziet lopen, aangestuurd door Modal.

### Fase 1 — Minimaal werkend product (stappen 0–8)
- Eén CSV met weekdata, nationaal niveau.
- Snelle intake, rollen, audit, priors met schuifjes, priorcheck, fitten (*Snel*/*Testen*/*Definitief*), diagnose met stoplichten en resultaten met intervallen.
- Holdout van 13 weken.
- Kosten en looptijd van een fit meten.

**Klaar als:** de grondwaarheidstest slaagt, en een gebruiker zonder MMM-kennis met de voorbeelddata in één sessie bij een groene diagnose komt.

### Fase 2 — Beslissen en vertrouwen (stappen 9–10, plus kalibratie)
- Budgetladder, drie rapportweergaven en HTML-export.
- Experimenten invoeren en als liftmeting meenemen in de fit.
- Data-adviseur ("volgende keer beter verzamelen").
- "Verouderd"-detectie op alle stappen.

**Klaar als:** het advies altijd met een kans en een interval komt, en een experiment aantoonbaar het interval van zijn kanaal versmalt.

### Fase 3 — Uitbreiden
- **Verbeterronde:** varianten met andere `l_max` (5/8/12), Fourier-termen (6/8/12) en prior-breedtes (0,8/1,0/1,2×). Score op holdout, met strafpunten voor slechte convergentie of onwaarschijnlijke resultaten.
- **Geo-panels** (`dims=("regio",)`).
- **Meerdere ruwe bestanden**: ontdekken, campagnenamen koppelen aan kanalen, afstemmen met financiën.
- **Experimentenplan** met onderscheidend vermogen (power analysis).
- **AI-assistent** die bevindingen in gewone taal uitlegt en de vragen stelt, zoals de regisseur in agent-mmm. Een taalmodel *legt uit en stelt voor*; de beslissingen blijven bij de gebruiker en de berekeningen bij de pipeline.

---

## 10. Risico's

| Risico | Gevolg | Maatregel |
|---|---|---|
| Te weinig data (< 52 weken) | Model niet te vertrouwen | Audit blokkeert; uitleg waarom |
| Kanalen bewegen samen (hoge VIF) | Kanalen niet te onderscheiden, ook al geeft het model getallen | Waarschuwen; aanbieden om ze samen te voegen; experiment voorstellen |
| `pymc-marketing` verandert zijn API | Code breekt of getallen verschuiven | Versies pinnen; grondwaarheidstest bij elke update |
| Modal-kosten lopen op | Onverwachte rekening | Limieten per gebruiker, standaard *Testen*, budgetlimiet in Modal |
| Gratis Supabase-limieten (500 MB DB, 1 GB opslag, 50 MB per upload) | Uploads of resultaten passen niet | Posteriors in het Modal Volume; alleen samenvattingen in Supabase; later Pro |
| Gedeelde database met ORBIT | Eén fout in RLS raakt ook ORBIT-data | Alleen `website_mmm_*`-tabellen aanraken; RLS-tests; later eventueel een eigen project |
| Gebruiker leest een puntschatting als waarheid | Verkeerde budgetbeslissing | Overal intervallen; geen getal zonder bandbreedte in rapporten |

---

## 11. Open beslissingen (voor jou)

1. **Wie zijn de gebruikers?** Alleen jijzelf en klanten van je bureau, of open aanmelding voor iedereen? Dat bepaalt aanmelden, limieten en kosten.
2. **Gedeelde inlog met ORBIT in GEO.** Is dat akkoord, of wil je later een apart Supabase-project (vraagt een upgrade naar Pro, of een project pauzeren)?
3. **Next.js** als frontend: akkoord?
4. **agent-mmm-code hergebruiken.** Eerst de auteur vragen naar de licentie, of alles zelf schrijven op basis van dit plan (mijn advies)?
5. **Budget voor Modal** per maand en per gebruiker.
6. **Productiebranch:** zal ik `main` aanmaken en Vercel daarop zetten?

---

## Bronnen in agent-mmm

| Onderwerp | Bestand |
|---|---|
| De route en poorten | `plugins/agent-mmm/commands/mmm-run.md` |
| Snelle intake | `plugins/agent-mmm/commands/mmm-intake-quick.md` |
| Volledige vragenlijst (39 vragen) | `plugins/agent-mmm/skills/mmm-intake-questionnaire/SKILL.md` |
| Spec en rollen | `plugins/agent-mmm/lib/agent_mmm/spec.py` |
| PyMC-modelbouw | `plugins/agent-mmm/lib/agent_mmm/backends/pymc_backend.py` |
| Fit-volgorde en sampler-profielen | `plugins/agent-mmm/lib/agent_mmm/fit_runner.py` |
| Priors en catalogus | `plugins/agent-mmm/lib/agent_mmm/prior_engine.py`, `references/prior_catalog.yaml` |
| Audit-drempels | `plugins/agent-mmm/lib/agent_mmm/data_audit.py` |
| Diagnose-drempels | `plugins/agent-mmm/lib/agent_mmm/diagnostics.py` |
| Budgetladder | `plugins/agent-mmm/lib/agent_mmm/budget.py` |
| Verbeterronde | `plugins/agent-mmm/lib/agent_mmm/iter_loop.py` |
