# mmm_ai: spelregels voor Claude

Ontwikkelomgeving voor Marketing Mix Models (MMM) met PyMC (pymc-marketing).
Voorlopig werken we alleen met **demodata** (`data/demo/`). Echte klantdata komt niet in deze repository.

## Waar alles staat

| Map / bestand | Inhoud | Herkomst |
|---|---|---|
| `.claude/commands/mmm-*.md` | De stappen (`/mmm-run` is de hoofdknop) | agent-mmm |
| `.claude/skills/mmm-*` | Naslagwerk per MMM-onderwerp | agent-mmm |
| `.claude/agents/agent-mmm.md` + `mmm-*` | Hoofdagent en specialisten | agent-mmm |
| `.claude/skills/pymc-*`, `arviz-*`, `nutpie-*`, `prior-*`, `bambi-*`, `pytensor-*` | Kennis van PyMC en pymc-marketing | PyMC Labs |
| `.claude/hooks/pymc/` | Bewakers die waarschuwen voor verkeerde PyMC-code | PyMC Labs |
| `lib/agent_mmm/` | De Python-code (data, model, diagnose, budget, rapporten) | agent-mmm |
| `references/` | Catalogi met priors en controlevariabelen, plus onderzoeksbronnen | agent-mmm |
| `tests/` | 578 tests | agent-mmm |
| `data/demo/example_dataset.csv` | 104 weken synthetische data met bekende uitkomst | decision-lab |
| `third_party/` | Licenties en het Modal-voorbeeld | zie `THIRD_PARTY.md` |

Alles is gekopieerd, er worden geen plugins gebruikt. Wijzigingen ten opzichte van de bron staan in `THIRD_PARTY.md`.

## Regels

1. **Werk via `/mmm-run`** en stop bij elke poort tot de gebruiker akkoord geeft. Sla geen stappen over.
2. **Laad de juiste PyMC Labs-skill** (`pymc-marketing-mmm`, `arviz-diagnostics`, `prior-elicitation`) voordat je pymc-marketing-, PyMC- of ArviZ-code schrijft.
3. **Gebruik de vaste versies** uit `requirements-lock.txt`: pymc-marketing 1.5.0, PyMC 6.4.0, ArviZ 1.3.0, pymc-extras 0.16.0 en Python 3.12. Upgrade niet zonder akkoord, en draai na een upgrade de tests.
   - Op 2026-12-06 zijn alle 578 tests geslaagd op deze versies, ook de test die echt een model fit.
   - De naslag is geschreven voor oudere versies: `mmm-api-reference` voor 1.1, de PyMC Labs-skills voor 1.2. In `.claude/rules/pymc-marketing.md` staat bovendien "1.2.0 vereist PyMC < 6.4". Die regel is achterhaald; de lock in deze repository gaat voor. Controleer bij twijfel een functie met `help()` of `inspect.signature()` in de geïnstalleerde versie, niet in de naslag.
4. **Python-omgeving:** `.venv-mmm/bin/python` (de commando's lezen `$MMM_PYTHON`). Is die er niet, maak hem dan aan:
   `uv venv .venv-mmm --python 3.12 && uv pip install --python .venv-mmm/bin/python -r requirements-lock.txt -e .`
5. **Rekenwerk:** het zware fitten gaat naar Modal (`modal_fit.py`, nog te bouwen), zodra de Modal-sleutels er zijn. Tot die tijd mag fitten lokaal, maar alleen op de demodata.
6. **Validatie:** het eindmodel fit je op álle data. Hoe betrouwbaar het is, toets je met time-slice cross-validation.
7. **Getallen:** noem alleen getallen die uit de uitvoer komen, altijd met hun interval (bijvoorbeeld 94% HDI). Verzin geen getallen.
8. **Opslag:** samenvattingen gaan naar Supabase-project GEO, in tabellen met het voorvoegsel `website_mmm_` en herkenbare kolomnamen. Raak andere tabellen in GEO niet aan.
9. **Demodata als toets:** de bekende ROAS is paid_search 2,0, social 3,5 en email 6,0. Een nieuwe opzet moet die waarden binnen de intervallen terugvinden.
10. **Geen geheimen in de repository.** Modal-tokens en Supabase-sleutels horen alleen in de omgevingsinstellingen of in Modal Secrets.

## PyMC Labs-richtlijnen

@.claude/rules/pymc-core.md
@.claude/rules/pymc-marketing.md

## Tests

```bash
.venv-mmm/bin/python -m pytest -q -m "not slow"   # snel, ~20 s
.venv-mmm/bin/python -m pytest -q -m slow         # fit echt een klein model
```
