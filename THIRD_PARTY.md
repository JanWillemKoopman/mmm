# Overgenomen onderdelen

Alles hieronder is in december 2026 gekopieerd, zodat deze repository niet afhankelijk is van plugins of updates van anderen.

## agent-mmm

- **Bron:** https://github.com/Yakoub-ai/agent-mmm, commit `3b596ac5dcaa7eb3f179974e3273f38b57dd5fb1`, map `plugins/agent-mmm` (versie 0.4.0)
- **Licentie:** in de bron staat geen LICENSE-bestand; `pyproject.toml` vermeldt "MIT". De eigenaar van deze repository heeft van de maker toestemming gekregen om alles te kopiëren. Bewaar dat bericht.
- **Overgenomen:** `lib/`, `references/`, `tests/`, `pyproject.toml`, `skills/` → `.claude/skills/`, `commands/` → `.claude/commands/`, `agents/` → `.claude/agents/`. De originele README staat in `third_party/agent-mmm-README.md`.
- **Wijzigingen:**
  - `${CLAUDE_PLUGIN_ROOT}` in commands en agents vervangen door `$(git rev-parse --show-toplevel)`, omdat dit geen plugin meer is
  - `tests/test_plugin_components.py` en `tests/test_project_scan.py` aangepast aan de nieuwe indeling; de componenten van PyMC Labs zijn uitgesloten van die tests
  - `tests/test_plugin_manifest.py` en `tests/schemas/` verwijderd, omdat er geen pluginmanifest meer is
  - één verwijzing in een commentaar in `lib/agent_mmm/project_scan.py` aangepast
  - alle bestanden in `.claude/agents/` (ook die van PyMC Labs): een blok "Doelgroep en toon (mmm_ai)" direct na de frontmatter (2026-12-06)
  - `lib/agent_mmm/meridian_runner.py` (2026-12-06): een landelijk model krijgt de jaarlijkse Fourier-termen uit de spec als controles, en `ModelSpec(knots=spec.trend.n_knots)` wordt doorgegeven. Zonder deze wijziging heeft Meridian geen seizoen
  - `lib/agent_mmm/fit_runner.py` (2026-12-17): de passing in de trainingsperiode gebruikt de voorspelde variabele `y` (of de doelkolom). Zonder deze wijziging pakte de functie de eerste variabele uit de posterior predictive; met een liftmeting in het model was dat `lift_measurements` in plaats van de omzet.
  - `lib/agent_mmm/backends/pymc_backend.py` (2026-12-17): `intercept_tvp_config` en `media_tvp_config` uit de modelconfiguratie worden omgezet naar `HSGPKwargs`, zodat een tijdsafhankelijk basisniveau met eigen instellingen (zoals een lengteschaal van 52 weken) vanuit een JSON-bestand kan worden opgegeven.

## PyMC Labs: pymc-modeling (plugins `pymc-core` en `pymc-marketing`)

- **Bron:** https://github.com/pymc-labs/pymc-modeling, commit `50fcfd015a98254378dfb1050df1742267ccb3c9` (pymc-core 6.4.0, pymc-marketing 1.2.0)
- **Licentie:** MIT. Zie `third_party/licenses/pymc-modeling-MIT.txt` en het LICENSE-bestand in elke skillmap.
- **Overgenomen:**
  - skills → `.claude/skills/`
  - commands (`diagnose`, `mmm-audit`) → `.claude/commands/`
  - agents (`model-reviewer`, `diagnostics-auditor`, `mmm-reviewer`) → `.claude/agents/`
  - `rules/AGENTS.md` → `.claude/rules/`
  - hookscripts → `.claude/hooks/pymc/`, aangesloten via `.claude/settings.json`
- **Wijzigingen:** geen. De hookcommando's verwijzen naar `$CLAUDE_PROJECT_DIR` in plaats van `${CLAUDE_PLUGIN_ROOT}`.

## PyMC Labs: decision-lab

- **Bron:** https://github.com/pymc-labs/decision-lab, commit `a68f1321b44eadf682612113162e4b73c4e76fb4`
- **Licentie:** Apache-2.0. Zie `third_party/licenses/decision-lab-Apache-2.0.txt`.
- **Overgenomen:**
  - `decision-packs/mmm/example-data/example_dataset.csv` → `data/demo/`. Synthetisch, 104 weken; de bekende ROAS is paid_search 2,0, social 3,5 en email 6,0.
  - `decision-packs/mmm/docker/modal_app/mmm_sampler.py` → `third_party/decision-lab/`, als voorbeeld voor `modal_fit.py`
- **Wijzigingen:** geen.

## Open data: CBS en KNMI (Swiss Sense-oefendataset)

- **Bron:**
  - CBS StatLine 83693NED (consumentenvertrouwen) en 86141NED (CPI 2025=100, categorie 051110 "Meubelen voor het huis"), via de OData-API van opendata.cbs.nl
  - KNMI daggegevens, station 260 De Bilt, etmaalgemiddelde temperatuur (TG)
- **Licentie:** CC BY 4.0, met bronvermelding CBS en KNMI.
- **Overgenomen:** de reeksen voor 2022 tot en met 2026 → `data/demo/bronnen/`, opgehaald op 17-12-2026.
- **Wijzigingen:** omgezet naar CSV. Bij KNMI is de temperatuur van tienden van graden omgerekend naar graden. Verder ongewijzigd.

## Google Trends: zoekinteresse "swiss sense" (Swiss Sense-oefendataset)

- **Bestand:** `data/demo/bronnen/google_trends_swiss_sense_nl.csv`
- **Bron:** Google Trends, zoekterm "swiss sense", Nederland, per maand, 2004 tot en met december 2026. Op 17-12-2026 door de gebruiker gedownload en aangeleverd.
- **Wat de waarde betekent:** relatieve zoekinteresse (0–100, het hoogste punt in de periode is 100), geen absoluut aantal zoekopdrachten.
- **Gebruik:** alleen om het seizoen en het jaarniveau van de synthetische omzet en de merkzoekopdrachten vorm te geven (`scripts/genereer_swiss_sense.py`). Bronvermelding: "Bron: Google Trends (www.google.com/trends)".
- **Wijzigingen:** geen.
