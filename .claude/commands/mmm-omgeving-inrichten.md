---
description: Richt de Python-omgeving voor een MMM-project in of controleer haar (uv, pyenv of venv). Laat de exacte installatiecommando's zien voordat er iets draait, legt een lock-bestand vast, en controleert of klantdata door git wordt genegeerd.
---

# MMM-omgeving inrichten

Alle andere commando's draaien in de projectomgeving die dit maakt. Draai het als eerste, zowel
in greenfield-projecten (lege map) als in brownfield-projecten (bestaande repo of bestaand model).

## Profielen

| Profiel | venv | Voor |
|---|---|---|
| `core` | `.venv-mmm` | Verkennen, opschonen, audit, tips over datakwaliteit. Snel te installeren. |
| `pymc` | `.venv-mmm` | `core` plus fitten met pymc-marketing. Standaard. |
| `meridian` | `.venv-meridian` | Google Meridian (TensorFlow). Een aparte venv, omdat die software botst met PyMC. |

Robyn draait alleen in R. Het wordt niet geïnstalleerd; `/mmm-model-bouwen` maakt in plaats
daarvan Robyn-code.

## Stappen

1. **Kijk wat er al is.** Zoek naar `.venv-mmm/`, `.venv-meridian/`, `mmm-workspace/`,
   `pyproject.toml`, `requirements*.txt` en bestaande modelcode. Heeft het project al een eigen
   omgeving (brownfield), meld dat dan en vraag of die hergebruikt moet worden
   (`MMM_PYTHON=/pad/naar/python` laat elk commando die gebruiken) of dat er een aparte komt.
   Installeer niet in een omgeving die je niet zelf hebt gemaakt.

2. **Vraag welk profiel** (standaard `pymc`) en welk hulpmiddel (standaard: `uv` als dat er is,
   anders `pyenv`, anders de `venv` van het systeem).

3. **Laat het plan zien.** In deze stap wordt niets geïnstalleerd:
   ```bash
   python3 -I "$(git rev-parse --show-toplevel)/lib/mmm_ai/env_setup.py" plan --profile PROFILE --tool TOOL
   ```
   Laat de gebruiker de commando's letterlijk zien. Zijn er **blokkades** (geen uv, geen passende
   Python onder pyenv), leg ze dan uit en stop. Installeer nooit uv, pyenv of Python voor de
   gebruiker met een gedownload script: noem het commando en laat de gebruiker het draaien.

4. **Voer pas uit na bevestiging van de gebruiker:**
   ```bash
   python3 -I "$(git rev-parse --show-toplevel)/lib/mmm_ai/env_setup.py" apply --profile PROFILE --tool TOOL --yes
   ```
   Dit installeert, schrijft `mmm-workspace/env/PROFILE.lock.txt` en draait daarna de
   gezondheidscheck.

5. **Lees de gezondheidscheck.** Die kan ook los:
   ```bash
   python3 -I "$(git rev-parse --show-toplevel)/lib/mmm_ai/env_setup.py" check --profile PROFILE
   ```
   - **Niet genegeerd door git** → leg uit dat `mmm-workspace/` spend- en verkoopdata van de
     klant gaat bevatten. Vraag het voordat je hun `.gitignore` aanpast; gaan ze akkoord, draai
     `check` dan opnieuw met `--fix-gitignore`.
   - **Bestanden uit de workspace worden al door git gevolgd** → de data staat misschien al in de
     git-geschiedenis. Zeg dat de gebruiker duidelijk; niet meer volgen haalt de geschiedenis niet
     weg.
   - **Waarschuwingen over versies** → draai `apply` opnieuw.

6. **Sluit af** met wat er is geïnstalleerd, waar het lock-bestand staat, en de volgende stap:
   `/mmm-data-verkennen` voor een map met ruwe exports, of `/mmm-intakegesprek` om de spec te
   schrijven.

## Regels

- Zet nooit inloggegevens in `.env`-bestanden in het project, in de spec of in argumenten van
  commando's. Inloggegevens voor een datawarehouse horen in de eigen kluis van de gebruiker of in
  omgevingsvariabelen.
- Commit het lock-bestand alleen als de gebruiker een herhaalbare omgeving in git wil; het bevat
  namen en versies van pakketten, geen data.
