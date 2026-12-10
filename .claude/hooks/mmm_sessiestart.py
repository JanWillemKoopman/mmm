#!/usr/bin/env python3
"""SessionStart hook: start every session in the right place.

* Setup not done yet (no Python environment or no finished setup in mmm-instellingen.json):
  Claude offers /mmm-setup.
* Setup done: Claude shows the MMM projects (local, plus Supabase when the user connected one)
  and asks whether to continue one or start a new model for a client.

A hook cannot call the Supabase connector, so it gives Claude instructions as context.
Standard library only; never fails the session (exit 0 on any error).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[2] / "lib"
sys.path.insert(0, str(LIB))

SETUP = """MMM-AI: DE SETUP IS NOG NIET GEDAAN ({reden}).

Begin je eerste antwoord hiermee, wat de gebruiker ook vraagt (behalve als de vraag duidelijk
niets met MMM te maken heeft): heet de gebruiker in 2 zinnen welkom bij mmm-ai (hulp bij het
maken van een media mix model) en zeg dat er eerst een korte setup nodig is. Vraag of je die nu
start. Zegt de gebruiker ja, of vroeg hij al om een MMM of om de setup, volg dan
`.claude/commands/mmm-setup.md` (hetzelfde als /mmm-setup).
Houd je aan "MMM voor beginners" in CLAUDE.md: kort, gewone taal.
"""

OVERZICHT = """MMM-PROJECTEN BIJ DE START VAN DEZE SESSIE (mmm-ai)

Doe dit in je eerste antwoord, vóór al het andere, wat de gebruiker ook vraagt (behalve als de vraag
duidelijk niets met MMM te maken heeft; zet het overzicht dan kort onder je antwoord):

{supabase}
2. Laat in gewone taal één klein tabelletje zien: klant, soort data (fictief/demo/echt), hoeveel van de
   15 stappen klaar zijn en de volgende stap (naam uit docs/stappenplan.md){waar}.
3. Vraag dan: "Wil je verder met een van deze modellen, of een nieuw model maken voor een klant?"
   Hoogstens 3 keuzes, advies voorop. Doe daarna niets tot de gebruiker kiest; volg /mmm-starten stap 0.
Is er nog geen enkel model, zeg dat in één zin en vraag of de gebruiker een nieuw model wil maken
(voor een klant, of eerst een proefrit op de demodata). Houd je aan "MMM voor beginners" in CLAUDE.md.

Lokale projecten (`python3 -I lib/mmm_ai/projecten.py lijst`):
{lokaal}
"""


def _context(base: Path) -> str:
    from mmm_ai import projecten as pj

    venv = base / ".venv-mmm" / "bin" / "python"
    inst = pj.lees_instellingen(base)
    if not venv.exists() and not os.environ.get("MMM_PYTHON"):
        return SETUP.format(reden="er is nog geen Python-omgeving .venv-mmm")
    if not inst.get("setup_klaar_op"):
        return SETUP.format(reden="mmm-instellingen.json meldt nog geen afgeronde setup")

    sb = pj.supabase_project(base)
    if sb:
        supabase = (f"1. Haal het overzicht uit Supabase-project `{sb}` met de Supabase-connector (execute_sql):\n"
                    f"   `{pj.SQL_OVERZICHT}`  Voeg het samen met de lokale lijst hieronder (zelfde slug =\n"
                    f"   hetzelfde model). Lukt dat niet, ga dan door met de lokale lijst en zeg dat in één zin.")
        waar = ", en of het model hier lokaal staat of alleen in Supabase"
    else:
        supabase = "1. Supabase staat uit (zie mmm-instellingen.json): gebruik alleen de lokale lijst hieronder."
        waar = ""
    lokaal = pj._md(pj.lijst(base), base).strip()
    return OVERZICHT.format(supabase=supabase, waar=waar, lokaal=lokaal)


def main() -> int:
    try:
        sys.stdin.read()
    except OSError:
        pass
    try:
        base = Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()
        out = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": _context(base)}}
        print(json.dumps(out, ensure_ascii=False))
    except Exception as exc:  # never block a session start
        print(f"mmm_sessiestart: overgeslagen ({exc})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
