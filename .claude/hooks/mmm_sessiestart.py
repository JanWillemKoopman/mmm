#!/usr/bin/env python3
"""SessionStart hook: make Claude open every session with an overview of the MMM projects.

A hook cannot call the Supabase connector, so it gives Claude two things as context:
the local project list (mmm-projecten/) and the instruction to fetch the Supabase overview
(website_mmm_overzicht) at its first reply, merge both, show them and ask what the user wants.
Standard library only; never fails the session (exit 0 on any error).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[2] / "lib"
sys.path.insert(0, str(LIB))


def _context(base: Path) -> str:
    from mmm_ai import projecten as pj

    rows = pj.lijst(base)
    lokaal = pj._md(rows, base).strip()
    return f"""MMM-PROJECTEN BIJ DE START VAN DEZE SESSIE (mmm_ai)

Doe dit in je eerste antwoord, vóór al het andere, wat de gebruiker ook vraagt (behalve als de vraag
duidelijk niets met MMM te maken heeft; zet het overzicht dan kort onder je antwoord):

1. Haal het overzicht uit Supabase-project GEO (id kosauqzjbpweluiqgmwv) met de Supabase-connector
   (execute_sql): `{pj.SQL_OVERZICHT}`
   Lukt dat niet (geen connector, fout), ga dan door met alleen de lokale lijst en zeg dat in één zin.
2. Voeg dat samen met de lokale lijst hieronder (zelfde slug = hetzelfde model).
3. Laat in gewone taal één klein tabelletje zien: klant, soort data (fictief/demo/echt), hoeveel van de
   15 stappen klaar zijn, de volgende stap (naam uit docs/stappenplan.md), en of het model hier lokaal
   staat of alleen in Supabase.
4. Vraag dan: "Wil je verder met een van deze modellen, of een nieuw model maken voor een klant?"
   Hoogstens 3 keuzes, advies voorop. Doe daarna niets tot de gebruiker kiest; volg /mmm-starten stap 1.
Is er nergens een model (lokaal én Supabase leeg), zeg dat in één zin en vraag of de gebruiker een
nieuw model voor een klant wil maken. Houd je aan "MMM voor beginners" in CLAUDE.md.

Lokale projecten (`python3 -I lib/mmm_ai/projecten.py lijst`):
{lokaal}
"""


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
