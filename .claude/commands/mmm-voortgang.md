---
description: "Laat zien waar een MMM-project staat: soort project, omgeving, data, de status van elke stap in de pipeline, verouderde uitvoer en wat er nu komt. Alleen-lezen; /mmm-starten gebruikt dezelfde scan om het werk voort te zetten."
---

# MMM-voortgang

1. Draai de scan (alleen-lezen):
   ```bash
   python3 -I "$(git rev-parse --show-toplevel)/lib/mmm_ai/project_scan.py" scan
   ```

2. Bestaat `mmm-workspace/leaderboard.json`, laat dan de top 3 runs en hun scores zien. Laat
   voor de laatste run in `mmm-workspace/runs/` de belangrijkste getallen uit `metrics.json`
   zien.

3. Vat samen in een paar regels:
   > **Project:** greenfield/brownfield, en waarom
   > **Klaar:** stappen die zijn gepasseerd of overgeslagen
   > **Aandacht nodig:** geblokkeerde of verouderde stappen, open vragen
   > **Volgende:** de volgende stap uit de scan en het bijbehorende commando

4. Bied `/mmm-starten` aan om vanaf daar verder te gaan. Start de volgende stap niet vanuit dit
   commando.
