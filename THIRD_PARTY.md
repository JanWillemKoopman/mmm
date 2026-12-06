# Overgenomen onderdelen

Alles hieronder is in december 2026 gekopieerd, zodat deze repository niet afhankelijk is van plugins of updates van anderen.

**Namen (2026-12-06):** alle overgenomen skills, agents en commando's hebben een Nederlandse naam gekregen; mappen, bestanden, `name:`-velden en alle verwijzingen (ook in `lib/agent_mmm/project_scan.py` en de tests) zijn aangepast. De vertaaltabel staat in `docs/namen.md`. Wie later een nieuwe versie van de bron overneemt, moet de namen opnieuw omzetten.

## agent-mmm

- **Bron:** https://github.com/Yakoub-ai/agent-mmm, commit `3b596ac5dcaa7eb3f179974e3273f38b57dd5fb1`, map `plugins/agent-mmm` (versie 0.4.0)
- **Licentie:** in de bron staat geen LICENSE-bestand; `pyproject.toml` vermeldt "MIT". De eigenaar van deze repository heeft van de maker toestemming gekregen om alles te kopiëren. Bewaar dat bericht.
- **Overgenomen:** `lib/`, `references/`, `tests/`, `pyproject.toml`, `skills/` → `.claude/skills/`, `commands/` → `.claude/commands/`, `agents/` → `.claude/agents/`. De originele README staat in `third_party/agent-mmm-README.md`.
- **Wijzigingen:**
  - verwijzingen `agent-mmm:mmm-…` naar skills vervangen door `mmm-…` (16 plekken in commands en agents), omdat er geen pluginnaam meer is (2026-12-06)
  - `${CLAUDE_PLUGIN_ROOT}` in commands en agents vervangen door `$(git rev-parse --show-toplevel)`, omdat dit geen plugin meer is
  - `tests/test_plugin_components.py` en `tests/test_project_scan.py` aangepast aan de nieuwe indeling; de componenten van PyMC Labs zijn uitgesloten van die tests
  - `tests/test_plugin_manifest.py` en `tests/schemas/` verwijderd, omdat er geen pluginmanifest meer is
  - één verwijzing in een commentaar in `lib/agent_mmm/project_scan.py` aangepast
  - alle bestanden in `.claude/agents/` (ook die van PyMC Labs): een blok "Doelgroep en toon (mmm_ai)" direct na de frontmatter (2026-12-06)
  - `lib/agent_mmm/meridian_runner.py` (2026-12-06): een landelijk model krijgt de jaarlijkse Fourier-termen uit de spec als controles, en `ModelSpec(knots=spec.trend.n_knots)` wordt doorgegeven. Zonder deze wijziging heeft Meridian geen seizoen

## PyMC Labs: pymc-modeling (plugins `pymc-core` en `pymc-marketing`)

- **Bron:** https://github.com/pymc-labs/pymc-modeling, commit `50fcfd015a98254378dfb1050df1742267ccb3c9` (pymc-core 6.4.0, pymc-marketing 1.2.0)
- **Licentie:** MIT. Zie `third_party/licenses/pymc-modeling-MIT.txt` en het LICENSE-bestand in elke skillmap.
- **Overgenomen:**
  - skills → `.claude/skills/`
  - commands (`diagnose`, `mmm-audit`) → `.claude/commands/`
  - agents (`model-reviewer`, `diagnostics-auditor`, `mmm-reviewer`) → `.claude/agents/`
  - `rules/AGENTS.md` → `.claude/rules/`
  - hookscripts → `.claude/hooks/pymc/`, aangesloten via `.claude/settings.json`
- **Wijzigingen** (2026-12-06, behalve de eerste):
  - de hookcommando's verwijzen naar `$CLAUDE_PROJECT_DIR` in plaats van `${CLAUDE_PLUGIN_ROOT}`
  - `.claude/hooks/pymc/pymc_hooks/env_probe.py`: zoekt ook in `.venv-mmm`, anders controleerde de versiebewaker de Python van het systeem
  - `.claude/rules/pymc-marketing.md`: de versieregel ("1.2.0 vereist PyMC < 6.4") vervangen door de versies uit `requirements-lock.txt`
  - `pymc-marketing-mmm` en `mmm-api-reference` (agent-mmm): een waarschuwing dat ze voor een oudere versie zijn geschreven
  - niet gebruikte skills verwijderd: `pymc-marketing-clv`, `pymc-marketing-choice`, `bambi-modeling`, `nutpie-sampling`, `pytensor-workflows`, met hun regels in `.claude/rules/`

## PyMC Labs: decision-lab

- **Bron:** https://github.com/pymc-labs/decision-lab, commit `a68f1321b44eadf682612113162e4b73c4e76fb4`
- **Licentie:** Apache-2.0. Zie `third_party/licenses/decision-lab-Apache-2.0.txt`.
- **Overgenomen:**
  - `decision-packs/mmm/example-data/example_dataset.csv` → `data/demo/`. Synthetisch, 104 weken; de bekende ROAS is paid_search 2,0, social 3,5 en email 6,0.
  - `decision-packs/mmm/docker/modal_app/mmm_sampler.py` → `third_party/decision-lab/`, als voorbeeld voor `modal_fit.py`
- **Wijzigingen:** geen.
