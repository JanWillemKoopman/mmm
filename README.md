# website + mmm_ai

Deze repository bevat twee dingen:

1. **Website**: `index.html` (testpagina), gedeployd via Vercel. Alleen deze pagina gaat naar Vercel, zie `.vercelignore`.
2. **mmm_ai**: een ontwikkelomgeving voor Marketing Mix Models met PyMC (pymc-marketing) in Claude Code. Je werkt met demodata; het rekenwerk gaat naar Modal en de resultaten naar Supabase.

## mmm_ai starten

Open deze repository in Claude Code (op het web of lokaal) en typ `/mmm-starten`.
De spelregels staan in `CLAUDE.md`, de herkomst van de overgenomen onderdelen in `THIRD_PARTY.md` en de planning in `docs/backlog-mmm.md`.

Python-omgeving (eenmalig per sessie):

```bash
uv venv .venv-mmm --python 3.12
uv pip install --python .venv-mmm/bin/python -r requirements-lock.txt -e .
.venv-mmm/bin/python -m pytest -q -m "not slow"
```
