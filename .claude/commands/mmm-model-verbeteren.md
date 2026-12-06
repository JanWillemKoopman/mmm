---
description: "Draai het verbetertoernooi: fit per ronde N modelvarianten, geef ze een score, en gebruik de posterior van de winnaar om de priors voor de volgende ronde aan te scherpen. Bewaart een leaderboard."
---

# MMM stap voor stap verbeteren

Draai de lus van toernooi plus verfijning met de posterior.

## Stappen

1. Controleer of `./mmm-workspace/spec.yaml` en `./mmm-workspace/priors/model_config.json` bestaan.

2. Vraag de gebruiker:
   - "Hoeveel toernooirondes? (standaard: 3)"
   - "Hoeveel varianten per ronde? (standaard: 4)"

3. Leg uit wat er gaat gebeuren:
   > Ik draai [rondes × varianten] modelinstellingen, geef elk een score op CV R² × (1 − overfit
   > gap) × convergence × aannemelijkheid, en gebruik daarna de posterior van het beste model om
   > de priors voor de volgende ronde aan te scherpen.

   Noem de tijd uit de rekenkrachtcheck, geen gok:
   ```bash
   python3 -I lib/mmm_ai/rekenkracht.py check --profiel cv --runs ROUNDS_X_VARIANTS_X_FOLDS
   ```
   `achtergrond` → op de achtergrond draaien en zeggen hoe lang; `modal` → stoppen en Modal
   aanraden zoals in `/mmm-model-doorrekenen` stap 3b, of minder rondes/varianten.

4. Draai het toernooi:
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "No MMM environment found. Run /mmm-omgeving-inrichten first."; exit 1; }
   "$PY" -P - "$(git rev-parse --show-toplevel)" <<'PYEOF'
   import sys, pathlib, json
   sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "lib"))

   import logging
   logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')

   from mmm_ai.iter_loop import run_tournament

   result = run_tournament(
       spec_path="./mmm-workspace/spec.yaml",
       model_config_path="./mmm-workspace/priors/model_config.json",
       max_rounds=MAX_ROUNDS,
       n_variants_per_round=N_VARIANTS,
       base=".",
   )

   print(f"\nTournament complete!")
   print(f"Best score: {result['best_score']:.3f}")
   print(f"Best run: {result['best_run_id']}")
   print(f"Leaderboard: ./mmm-workspace/leaderboard.json")

   # Show top 3
   print("\nTop 3 runs:")
   for i, entry in enumerate(result['leaderboard'][:3]):
       print(f"  {i+1}. {entry['run_id']} | score={entry['score']:.3f} | R²={entry.get('r2_insample', 'N/A')}")
   PYEOF
   ```
   Vervang `MAX_ROUNDS` en `N_VARIANTS` door de keuzes van de gebruiker.

5. Laat het leaderboard zien: `cat ./mmm-workspace/leaderboard.json | python3 -m json.tool | head -80`

6. Wijs de beste run aan en raad hem aan voor de rapportage:
   > Het toernooi is klaar. Beste run: `<run-id>` (score: X.XXX)
   >
   > Draai `/mmm-model-controleren` voor het volledige diagnoserapport van de beste run, en daarna
   > `/mmm-rapporten` voor de rapporten aan stakeholders.
