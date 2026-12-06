# Overgenomen onderdelen

Overgenomen code staat in deze repository zelf, zodat ze niet afhankelijk is van plugins of updates van anderen.

## MMM-toolkit

- **Wat:** delen van `lib/mmm_ai/`, `references/`, `tests/`, `pyproject.toml` en de skills, agents en commando's in `.claude/` die niet van PyMC Labs zijn, zijn afgeleid van een extern open-sourceproject (december 2026). Ze zijn sindsdien hernoemd, vertaald en aangepast.
- **Licentie:** MIT. De naamsvermelding en de licentietekst staan in `third_party/licenses/mmm-toolkit-MIT.txt`. Dat bestand moet blijven staan zolang deze code in de repository zit.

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
  - `pymc-mmm` (voorheen `pymc-marketing-mmm`) en `mmm-pymc-marketing-naslag`: een waarschuwing dat ze voor een oudere versie zijn geschreven
  - `.claude/hooks/pymc/pymc_hooks/workflow_guard.py`: een fit wordt alleen herkend aan de naam van het script (fit, sample, train, runner), niet meer aan elk Pythoncommando met "mmm" of "model" erin; testruns tellen niet mee
  - niet gebruikte skills verwijderd: `pymc-marketing-clv`, `pymc-marketing-choice`, `bambi-modeling`, `nutpie-sampling`, `pytensor-workflows`, met hun regels in `.claude/rules/`

## PyMC Labs: decision-lab

- **Bron:** https://github.com/pymc-labs/decision-lab, commit `a68f1321b44eadf682612113162e4b73c4e76fb4`
- **Licentie:** Apache-2.0. Zie `third_party/licenses/decision-lab-Apache-2.0.txt`.
- **Overgenomen:**
  - `decision-packs/mmm/example-data/example_dataset.csv` → `data/demo/`. Synthetisch, 104 weken; de bekende ROAS is paid_search 2,0, social 3,5 en email 6,0.
  - `decision-packs/mmm/docker/modal_app/mmm_sampler.py` → `third_party/decision-lab/`, als voorbeeld voor `modal_fit.py`
- **Wijzigingen:** geen.
