# Voorbeeldrapport Van den Udenhout (fictieve proefdata)

Eindresultaat van een volledige `/mmm-starten` op de **fictieve** proefdata in `data/udenhout/`.
De cijfers laten zien hoe de werkwijze werkt; het zijn geen echte cijfers van Van den Udenhout.

| Bestand | Voor wie | Inhoud |
|---|---|---|
| `rapport_cmo.md` | CMO / marketingleiding | Advies budget 2027, kosten per lead per kanaal, acties met eigenaar en datum |
| `presentatie_cmo.md` | CMO | Opzet per dia: kopregel, inhoud, grafiek, sprekersnotitie, verwachte vragen |
| `rapport_data_analisten.md` | Data-analisten | Data, modelkeuzes, priors, validatie, diagnostiek, beperkingen, opnieuw draaien |
| `rapport_data_analisten.pdf` | Data-analisten | PDF met grafieken: opbouw van de leads (basislijn + kanalen) over de tijd, bijdrage per kanaal per week, adstock, verzadigingscurves, kosten per lead, aanname vooraf tegen na de data, voorspeltoets en diagnostiek. Opnieuw maken: `scripts/rapport_pdf_udenhout.py` |
| `testplan_udenhout.md` | Beide | Regiotest-gevoeligheid en het besluit over 2027 |
| `budget/` | Beide | Budgetscenario's (Engels, uitvoer van agent-mmm) met grafieken |
| `figures/` | Beide | Grafieken van het eindmodel |
| `mmm_report.html` | Beide | Interactief rapport (Engels, uitvoer van agent-mmm), werkt zonder internet |

Model: `2026-12-06_udenhout_final_B` · pymc-marketing 1.5.0 · PyMC 6.4.0 · ArviZ 1.3.0.
Het rekenresultaat zelf (`model.nc`) staat niet in git; opnieuw maken: zie `rapport_data_analisten.md`, paragraaf 10.
Eigenaren in de actietabellen zijn rollen; vul namen in voordat je deelt.
