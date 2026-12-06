---
description: Data van de gebruiker (CSV of Excel, geplaatst in de chat) onderzoeken, samen schoonmaken en opslaan in Supabase. Dit is de standaardmanier om data in een MMM-project te krijgen.
---

# MMM data uploaden

De gebruiker plaatst een bestand (of meerdere) in de chat. Jij onderzoekt het, bewerkt het samen met de gebruiker tot een
nette tabel, en schrijft het naar het eigen Supabase-project. Zo is er maximale flexibiliteit: elk bestand mag, en alles
loopt via jou. De communicatieregels uit `CLAUDE.md` gelden (Nederlands, eerst de conclusie, termen uitleggen, keuzes uitleggen).

**Veiligheidsregels (altijd):**
- Echte bedrijfsdata komt **nooit in git**. Zet een geüpload bestand meteen in `data/raw/` (staat in `.gitignore`) en controleer
  dat met `git check-ignore -v data/raw/<bestand>`. Laat het bestand niet ergens anders in de repository staan.
- Schrijf nooit bedrijfsgegevens in commitberichten, in documenten in de repository of in het chatbericht dat langer is dan nodig.
- Toon de Supabase-sleutel nooit en vraag er nooit om in de chat; die staat in de omgevingsvariabelen.
- Schrijf pas naar Supabase na een **expliciet akkoord** van de gebruiker (stap 6).

## Stappen

1. **Controleer de verbinding met Supabase.**
   ```bash
   PY="${MMM_PYTHON:-.venv-mmm/bin/python}"
   [ -x "$PY" ] || { echo "Geen omgeving. Draai eerst /mmm-setup."; exit 1; }
   "$PY" -I scripts/supabase_opslaan.py controleer
   ```
   Lukt dit niet, leg dan in gewone taal uit wat er mist en verwijs naar `docs/supabase.md`. Ga niet door: zonder
   Supabase kan het resultaat niet worden bewaard (een cloudsessie is tijdelijk).

2. **Vraag om het bestand, als het er nog niet is.** Vertel in twee zinnen wat nodig is: een uitkomst per periode (omzet of
   leads), de besteding per kanaal, minimaal ongeveer 2 jaar weekdata. Meerdere bestanden mogen (bijvoorbeeld een export per
   platform plus een financieel overzicht). Vind het pad van het geplaatste bestand in het bericht van de gebruiker; zoek het
   anders met `find / -newer CLAUDE.md -type f \( -name "*.csv" -o -name "*.xlsx" -o -name "*.xls" \) 2>/dev/null | head`.
   Kopieer het naar `data/raw/` en voer de `git check-ignore`-controle uit.

3. **Onderzoek wat erin zit (alleen lezen).** Draai `/mmm-discover` op `data/raw`. Bij een Excel-bestand met meerdere bladen
   toon je de bladen en vraag je welk blad je moet gebruiken. Vat de bevindingen samen in gewone taal en leg de vragen
   voor die de gebruiker moet beantwoorden: welke kolom is de datum, welke de uitkomst, welke bestedingen horen bij welk
   kanaal, in welke valuta, per dag of per week. **Poort:** ga pas door als de blokkerende vragen zijn beantwoord.

4. **Bewerk tot één nette tabel.** Doel: een rij per periode, een datumkolom met de naam `date`, de uitkomst, een bestedingskolom
   per kanaal en eventueel controlevariabelen (prijs, concurrentie, acties).
   - Lange exports met campagnenamen: `/mmm-map-channels` (campagnes naar kanalen, met regels die de gebruiker kan nalezen).
   - Bestedingen tegen de boekhouding leggen: `/mmm-reconcile`.
   - Gaten, dubbele regels, dagen naar weken: `/mmm-prepare-data`. Leg elke keuze voor het opvullen van gaten uit (wat, waarom,
     alternatief, gevolg) en laat de gebruiker die bevestigen; een ontbrekende uitkomst vul je **nooit** op.
   - Is het bestand al netjes, dan hoef je niets te bewerken; zeg dat dan ook.
   Schrijf het resultaat naar `data/schoon/<naam>.csv`.
   Schrijf ook `data/schoon/<naam>_bewerkingen.md`: in gewone taal en zonder bedrijfsgegevens wat je hebt gedaan (gekozen kolommen,
   hernoemd, kanaaltoewijzing, opgevulde gaten met de regel, verwijderde rijen met het aantal). Dit wordt mee opgeslagen, zodat
   later te zien is wat er met de data is gebeurd.

5. **Laat de gebruiker de uitkomst zien en controleren.** Toon: aantal perioden en de eerste en laatste datum, de kolommen
   met hun rol, het aantal ontbrekende waarden per kolom, de eerste en laatste regels. Draai `/mmm-analyze-data` of de korte
   controle en geef een oordeel in gewone taal: genoeg perioden? genoeg kanalen? zijn er afwijkende weken?
   Zeg het eerlijk als de data te weinig is voor een betrouwbaar MMM.

6. **Poort: akkoord om op te slaan.** Vraag expliciet of je dit mag opslaan in hun Supabase-project, onder welke naam en voor
   welk bedrijf. Dit is het moment waarop de data de sessie verlaat. Ga alleen door na een duidelijk ja.

7. **Sla op in Supabase.**
   ```bash
   "$PY" -I scripts/supabase_opslaan.py upload-data --csv data/schoon/<naam>.csv --naam "<naam>" \
       --bedrijf "<bedrijf>" --bewerkingen-bestand data/schoon/<naam>_bewerkingen.md
   ```
   Staat de spec er al (`mmm-workspace/spec.yaml`), sla die dan ook op met de Python-functie `sla_spec_op`.
   Controleer daarna dat het teruggelezen resultaat klopt:
   ```bash
   "$PY" -I scripts/supabase_opslaan.py laad-data --dataset "<naam>" --uit /tmp/controle.csv
   ```
   Vergelijk het aantal rijen en kolommen met wat je hebt geüpload en meld het resultaat. Verwijder `/tmp/controle.csv` daarna.

8. **Ruim op en ga verder.** Vraag of de ruwe bestanden in `data/raw/` en de bewerkte bestanden in `data/schoon/` van deze sessie
   mogen worden verwijderd (aanbevolen zodra de data in Supabase staat en teruggelezen is; de data blijft in Supabase).
   Zeg waar het MMM verder gaat: `/mmm-run` of `/mmm-intake`, met de data opgehaald via
   `scripts/supabase_opslaan.py laad-data --dataset "<naam>" --uit data/<naam>.csv`.

## Als iets niet lukt
- **Excel lukt niet te lezen:** controleer het blad (`--blad`); bij een wachtwoordbeveiligd bestand: vraag de gebruiker een onbeveiligde kopie te plaatsen.
- **Datumkolom niet te lezen:** vraag welk formaat het is (dd-mm-jjjj of jjjj-mm-dd) en converteer vóór het opslaan.
- **Kolommen met tekst:** die worden overgeslagen bij het opslaan (alleen getallen kunnen in het model). Meld welke dat zijn.
