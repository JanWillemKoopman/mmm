# mmm-ai

Maak een **media mix model** (MMM) met hulp van Claude Code, stap voor stap en in gewone taal.

Een media mix model laat zien welk deel van je resultaat (leads, omzet) door elk marketingkanaal
komt, en wat er ook zonder marketing was gebeurd. Daarmee verdeel je je budget beter. Je hebt
geen kennis van statistiek nodig: Claude legt elke stap uit en vraagt alleen wat jij het beste weet.

Het rekenwerk gebeurt met [PyMC-Marketing](https://www.pymc-marketing.io/).

mmm-ai is gemaakt voor **Claude Code op het web**: je werkt in de browser, Claude rekent in de
sessie. Je hoeft niets op je eigen computer te installeren.

## Zo begin je

1. Maak een kopie van deze repository in je eigen GitHub-account (een fork, of "Use this
   template").
2. Ga naar [claude.ai/code](https://claude.ai/code), koppel je GitHub en start een sessie met
   jouw kopie.
3. Typ `/mmm-setup`, of zeg gewoon "ik wil een media mix model maken".

Claude helpt je daarna met:

- **Python:** de rekensoftware installeren (een paar minuten).
- **Opslag:** kiezen of je je modellen ook in je eigen Supabase-database bewaart. Dat is
  optioneel; zonder Supabase werkt alles ook.
- **Proefrit:** een eerste model op de demodata, met een bekende uitkomst.

Daarna start je een model voor een klant met `/mmm-starten`. Elke nieuwe sessie begint met een
overzicht van je modellen.

## Wat heb je nodig?

- Een Claude-account met Claude Code op het web.
- Weekdata: per week de bestedingen per kanaal en het resultaat (bijvoorbeeld leads), het liefst
  twee jaar of meer.
- Aangeraden: een eigen [Supabase](https://supabase.com/)-project, gekoppeld als connector in
  Claude. Op het web wordt de computer van je sessie na een tijdje opgeruimd; Supabase bewaart
  dan de samenvatting van je modellen.
- Alleen voor zware modellen: [Modal](https://modal.com/), extra rekenkracht die je per minuut
  betaalt. Claude controleert vóór elke berekening of de sessie het aankan, en raadt Modal pas
  aan als dat niet zo is (bijvoorbeeld bij data per regio of veel modellen tegelijk).

Werk je liever in de terminal op je eigen computer? Dat kan ook; je hebt dan
[uv](https://docs.astral.sh/uv/) nodig.

## Jouw data blijft van jou

Klantdata en modellen staan in `mmm-projecten/` en gaan nooit mee in git. Je persoonlijke
instellingen staan in `mmm-instellingen.json`, ook buiten git. Er staan geen sleutels of
wachtwoorden in deze repository.

## Meer weten

- `docs/stappenplan.md`: de 15 stappen van een model.
- `docs/begrippen.md`: de begrippen in gewone taal.
- `CLAUDE.md`: de spelregels voor Claude.
- `THIRD_PARTY.md`: welke onderdelen van andere open-sourceprojecten komen.

## Licentie

MIT, zie `LICENSE`. Overgenomen onderdelen hebben hun eigen licentie, zie `THIRD_PARTY.md`.
