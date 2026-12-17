"""Maak de modeldata voor Swiss Sense uit de synthetische dataset (stap 5 van /mmm-run).

Vijf stappen, elk vastgelegd in mmm-workspace/data/voorbereiding.md:
1. Ontbrekende folderweken invullen met het gemiddelde van de twee weken ervoor en erna.
2. Kolom `trend` toevoegen (jaren sinds de eerste week).
3. Meetbreuk in de Meta-kosten opsporen en corrigeren: de kosten per 1.000 vertoningen van Meta
   worden vergeleken met die van de andere online kanalen; de grootste sprong in die verhouding
   is het breekpunt.
4. Doorlopende controlevariabelen standaardiseren (kolommen met `_z`).

Gebruik: .venv-mmm/bin/python scripts/voorbereiding_swiss_sense.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BRON = ROOT / "data" / "demo" / "swiss_sense_synthetisch.csv"
UIT = ROOT / "mmm-workspace" / "data" / "swiss_sense_modeldata.csv"
VERSLAG = ROOT / "mmm-workspace" / "data" / "voorbereiding.md"
EXP = ROOT / "data" / "demo" / "swiss_sense_experimenten.csv"

STANDAARDISEREN = ["korting_basis_pct", "extra_korting_pct", "winkels_nl",
                   "consumentenvertrouwen_grote_aankopen", "prijsindex_woninginrichting",
                   "temperatuur_gem", "concurrent_mediadruk", "trend"]


def nl(x: float, d: int = 2) -> str:
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main() -> None:
    df = pd.read_csv(BRON, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    regels = ["# Voorbereiding van de modeldata", "",
              "*Gemaakt met `scripts/voorbereiding_swiss_sense.py`. Bron: `data/demo/swiss_sense_synthetisch.csv`. "
              "Resultaat: `mmm-workspace/data/swiss_sense_modeldata.csv`.*", ""]

    # 1. folders invullen
    rijen = []
    for kol in ("folders", "folders_oplage"):
        for i in df.index[df[kol].isna()]:
            buren = df[kol].iloc[[j for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(df)]].dropna()
            df.loc[i, kol] = buren.mean()
            rijen.append(f"| {df.loc[i, 'date']:%Y-%m-%d} | `{kol}` | leeg | {nl(df.loc[i, kol], 0)} |")
    regels += ["1. **Ontbrekende folderweken ingevuld** met het gemiddelde van de twee weken ervoor en erna. "
               "Swiss Sense gaf in de intake aan dat de folders wel liepen; met 0 invullen zou het effect van "
               "folders te laag maken.", "", "| Week | Kolom | Was | Wordt |", "|---|---|---|---|", *rijen, ""]

    # 2. trend
    df["trend"] = np.arange(len(df)) / 52.0
    regels += ["2. **Kolom `trend` toegevoegd**: de tijd in jaren sinds de eerste week (0 tot 4). Zo kan het model "
               "geleidelijke veranderingen in het bedrijf los zien van de media.", ""]

    # 3. meetbreuk Meta: verhouding kosten per 1.000 vertoningen t.o.v. de andere online kanalen
    def kosten(k, eenheid):
        return df[k] / df[eenheid].replace(0, np.nan)
    andere = pd.concat([np.log(kosten("online_video", "online_video_impressies")),
                        np.log(kosten("display", "display_impressies")),
                        np.log(kosten("search_generic", "search_generic_klikken")),
                        np.log(kosten("shopping_pmax", "shopping_klikken"))], axis=1)
    andere = andere - andere.mean()
    verhouding = (np.log(kosten("meta", "meta_impressies")) - andere.mean(axis=1)).to_numpy()
    ok = ~np.isnan(verhouding)
    beste, sse_min = None, np.inf
    for k in range(26, len(df) - 26):
        a, b = verhouding[:k][ok[:k]], verhouding[k:][ok[k:]]
        sse = ((a - a.mean()) ** 2).sum() + ((b - b.mean()) ** 2).sum()
        if sse < sse_min:
            beste, sse_min = k, sse
    a, b = verhouding[:beste][ok[:beste]], verhouding[beste:][ok[beste:]]
    factor = float(np.round(np.exp(b.mean() - a.mean()), 2))
    breuk = df.loc[beste, "date"]
    df.loc[beste:, "meta"] = df.loc[beste:, "meta"] / factor
    regels += [f"3. **Meetbreuk in de Meta-kosten gecorrigeerd.** De kosten per 1.000 vertoningen van Meta stijgen "
               f"vanaf de week van {breuk:%d-%m-%Y} in één keer ongeveer {nl(100 * (factor - 1), 0)}% harder dan bij de "
               f"andere online kanalen (online video, display, search, shopping). Een breekpuntanalyse op de "
               f"verhouding tussen die kosten vindt de sprong in die week, met een factor van {nl(factor)}. Het bereik "
               f"verandert niet mee. Navraag bij Swiss Sense (aanname in de rol van de klant): sinds juni 2024 zitten "
               f"bureaukosten in de Meta-kolom. Vanaf de week van {breuk:%d-%m-%Y} is `meta` daarom gedeeld door "
               f"{nl(factor)}, zodat alle kanalen in netto mediakosten staan. Zonder deze correctie zou de ROAS van "
               f"Meta na juni 2024 ongeveer {nl(100 * (1 - 1 / factor), 0)}% te laag uitkomen.",
               "   De bedragen van de Meta-proef in de spec (besteding en ingehouden besteding per week) zijn op "
               "dezelfde manier gecorrigeerd.", ""]

    # 4. standaardiseren
    tabel = ["| Origineel | In het model | Gemiddelde | Standaardafwijking |", "|---|---|---|---|"]
    for k in STANDAARDISEREN:
        m, s = df[k].mean(), df[k].std()
        df[f"{k}_z"] = (df[k] - m) / s
        tabel.append(f"| `{k}` | `{k}_z` | {nl(m)} | {nl(s)} |")
    regels += ["4. **Doorlopende controlevariabelen gestandaardiseerd** (kolommen met `_z`): waarde min het "
               "gemiddelde, gedeeld door de standaardafwijking. pymc-marketing schaalt de omzet naar 0–1, maar laat "
               "controlevariabelen zoals ze zijn. Een prijsindex rond 100 of een winkelaantal rond 70 maakt het "
               "rekenwerk dan instabiel, omdat die bijna niet te onderscheiden zijn van het vaste basisniveau.", "",
               *tabel, "", "Verder is niets veranderd.", ""]

    # 5. seizoen per kalendermaand: deel van de 7 dagen van de week dat in die maand valt
    maanden = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]
    dagen = np.stack([(df["date"] + pd.Timedelta(days=d)).dt.month.to_numpy() for d in range(7)], axis=1)
    for m in range(2, 13):  # januari is het referentieniveau
        df[f"maand_{maanden[m - 1]}"] = (dagen == m).mean(axis=1).round(4)
    regels += ["5. **Seizoen per kalendermaand toegevoegd** (`maand_feb` tot en met `maand_dec`): het deel van de "
               "week dat in die maand valt. Januari is het referentieniveau. Zo kan het model een grillig "
               "seizoenspatroon volgen (pieken in januari, augustus en november) zonder dat een kanaal waarvan het "
               "budget met het seizoen meebeweegt dat patroon naar zich toe trekt.", ""]

    UIT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(UIT, index=False)
    VERSLAG.write_text("\n".join(regels))

    # proefbedragen voor de spec (gecorrigeerd voor de meetbreuk)
    exp = pd.read_csv(EXP)
    proef = {}
    for _, r in exp.iterrows():
        f = factor if pd.Timestamp(r["start"]) >= breuk else 1.0
        # x = besteding per week tijdens de test, delta_x = ingehouden besteding per week (zie fit_runner)
        proef[r["uitkomstmaat"]] = {"baseline_spend": round(r["besteding_per_week_tijdens_test"] / f, 2),
                                    "spend_during_test": round(r["extra_besteding_per_week_zonder_holdout"] / f, 2),
                                    "lift_absolute": float(r["gemeten_extra_omzet_per_testweek"]),
                                    "lift_se": float(r["standaardfout_per_testweek"])}
    print(json.dumps({"breuk": f"{breuk:%Y-%m-%d}", "factor": factor, "proef": proef}, indent=1))


if __name__ == "__main__":
    main()
