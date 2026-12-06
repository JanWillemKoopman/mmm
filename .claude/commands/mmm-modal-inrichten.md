---
description: Richt Modal in (rekenkracht in de cloud, betaald per minuut) voor fits die te zwaar zijn voor de sessie in Claude Code. Alleen als de rekenkrachtcheck (lib/mmm_ai/rekenkracht.py) of een mislukte fit dat zegt. Leidt de gebruiker door een account, een token in de omgevingsinstellingen en een proefrit.
---

# Modal inrichten: extra rekenkracht, alleen als het nodig is

De meeste modellen zijn prima te fitten in de sessie van Claude Code. Gebruik dit alleen als
`python3 -I lib/mmm_ai/rekenkracht.py check ...` `modal` zegt, of als `na-fout` zegt dat een fit
zonder geheugen of tijd kwam te zitten. Volg "MMM voor beginners" in `CLAUDE.md`; elk bericht
begint met `**Modal, stap N van 4 – <naam>**`.

## 1. Uitleggen en akkoord

In hoogstens 4 zinnen: het model is te zwaar voor deze sessie (zeg waarom, uit de check: tijd,
geheugen of schijf); Modal huurt per minuut een grotere computer en stopt als het werk klaar is;
een nieuw account krijgt elke maand gratis tegoed (kijk naar het actuele aanbod op modal.com, noem
geen getal uit je geheugen); de kosten staan in het dashboard van Modal, waar je ook een
uitgavengrens kunt zetten. Noem ook in één zin de alternatieven: een lichter profiel, minder runs
of minder regio's.
**Vraag:** Modal nu inrichten, of eerst een lichter alternatief?

## 2. Account en sleutel (dit doet de gebruiker)

Zeg de gebruiker, stap voor stap:
1. Maak een account op https://modal.com (inloggen met GitHub mag).
2. In het dashboard van Modal: Settings → API Tokens → New Token. Je krijgt een **token id** en een
   **token secret**.
3. Zet beide in de instellingen van de Claude Code-omgeving, nooit in de chat:
   open op claude.ai/code het omgevingsmenu in de titelbalk van de sessie → de omgeving → Edit →
   Environment variables, en voeg toe:
   `MODAL_TOKEN_ID=...` en `MODAL_TOKEN_SECRET=...`. Start daarna een nieuwe sessie (variabelen
   worden bij de start gelezen).
   Zeg erbij: deze worden bij de omgeving bewaard, dus gebruik alleen een omgeving die van jou
   is, niet een die met de organisatie wordt gedeeld.
4. Optioneel, wel aangeraden: zet een maandelijkse uitgavengrens in het dashboard van Modal.

Gebruik `request_credential` of `update_environment` niet voor deze tokens: de Modal-client leest
ze uit omgevingsvariabelen, en geheimen gaan nooit via de chat of een tool die jij aanroept.

## 3. Verbinding testen

In de nieuwe sessie:

```bash
test -n "$MODAL_TOKEN_ID" && test -n "$MODAL_TOKEN_SECRET" && echo "sleutels aanwezig"
uvx --from modal modal token info
```

* Sleutels ontbreken → stap 2.3 is niet gedaan, of de sessie startte daarvoor; vraag om een nieuwe
  sessie.
* Een weigering van het netwerk door de proxy (geen inlogfout) → de omgeving laat Modal niet toe.
  Lees de aanwijzingen van de omgevingstools (`get_environment`) en sta, met akkoord van de
  gebruiker, de hosts `api.modal.com` en `modal.com` toe.
* Een inlogfout → het token is fout of ingetrokken; maak een nieuw in stap 2.

## 4. Proefrit, dan de echte berekening

Eerst de kleinst mogelijke run (een paar minuten, een paar cent), zodat de eerste echte run niet op
de inrichting stukloopt:

```bash
uvx --from modal modal run scripts/modal_fit.py --profiel smoke --run-id modal_proef
```

De eerste run bouwt de software op Modal (enkele minuten); latere runs starten sneller. Zegt hij
`Klaar:`, dan staat de runmap in `mmm-workspace/runs/modal_proef/`. Verwijder die proefrun daarna
(`rm -r mmm-workspace/runs/modal_proef`).

Daarna de echte fit, met het profiel dat de gebruiker koos:

```bash
uvx --from modal modal run scripts/modal_fit.py --profiel final [--holdout auto]
```

Een grotere machine voor regionale (geo-)modellen: `MMM_MODAL_CPU=16 MMM_MODAL_GB=64` vóór het
commando. Ga daarna verder met de gewone stappen (diagnose, validatie) op de gedownloade run,
precies zoals bij een run die hier is gefit; `metrics.json` legt `gerekend_op: modal` vast.

Lange runs: start het commando op de achtergrond en zeg de gebruiker hoe lang het kan duren (de
check geeft een schatting; Modal is meestal 2 tot 4 keer sneller dan deze sessie).

## Regels

* Vraag, toon of bewaar nooit een Modal-token in de chat, de repository of `mmm-instellingen.json`.
* Modal kost geld: zeg dat altijd vóór de eerste run, en start nooit een run waar de gebruiker
  niet mee akkoord ging.
* Leg vast dat Modal is ingericht: `python3 -I lib/mmm_ai/projecten.py instellingen --modal`.
