"""Blinde toets: leg de uitkomsten van het model naast de 'waarheid' van de synthetische dataset.

Leest data/demo/swiss_sense_waarheid.md (alleen hier, nooit in de modellen) en
docs/swiss-sense/rapport/analyse.json, en schrijft docs/swiss-sense/rapport/blinde_toets.json.

Twee onderdelen:
1. Per kanaal en per groep: de echte ROAS en bijdrage naast de schatting met 90%-interval.
2. De budgetscenario's van het model doorgerekend met de échte responscurves: wat zou er
   werkelijk gebeuren als Swiss Sense het advies volgt? Zelfde rekenwijze als in het model
   (laatste 52 weken, elk kanaal houdt zijn weekpatroon en wordt met één factor geschaald).

Gebruik: .venv-mmm/bin/python scripts/blinde_toets_swiss_sense.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WAARHEID = ROOT / "data" / "demo" / "swiss_sense_waarheid.md"
DATA = ROOT / "data" / "demo" / "swiss_sense_synthetisch.csv"
ANALYSE = ROOT / "docs" / "swiss-sense" / "rapport" / "analyse.json"
UIT = ROOT / "docs" / "swiss-sense" / "rapport" / "blinde_toets.json"
L_MAX = 12            # zoals in scripts/genereer_swiss_sense.py
META_BREUK = pd.Timestamp("2024-06-03")   # gerapporteerde Meta-kosten vanaf hier 10% te hoog
OFFLINE = {"tv", "radio", "folders"}


def nl_getal(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def lees_waarheid() -> tuple[dict, dict]:
    tekst = WAARHEID.read_text()
    roas, param = {}, {}
    for regel in tekst.splitlines():
        m = re.match(r"\| `(\w+)` \| (online|offline) \| € ([\d,]+) mln \| ([\d,]+) \| ([\d,]+) \| \*\*([\d,]+)\*\* \| (\d+)%", regel)
        if m:
            roas[m[1]] = {"winkel": nl_getal(m[4]), "online": nl_getal(m[5]), "totaal": nl_getal(m[6]),
                          "aandeel_winkel": int(m[7]) / 100, "besteding_totaal": nl_getal(m[3]) * 1e6}
        m = re.match(r"\| `(\w+)` \| (winkel|online) \| `(\w+)` \| ([\d,]+) \| ([\d,]+) \| ([\d.,]+) \| ([\d.,]+) \|", regel)
        if m:
            param[(m[1], m[2])] = {"invoer": m[3], "alpha": nl_getal(m[4]), "lam": nl_getal(m[5]),
                                   "schaal": nl_getal(m[6]), "beta": nl_getal(m[7])}
    return roas, param


def adstock(x: np.ndarray, alpha: float) -> np.ndarray:
    if alpha <= 0:
        return x.astype(float).copy()
    w = alpha ** np.arange(L_MAX)
    w = w / w.sum()
    out = np.zeros(len(x))
    for k, wk in enumerate(w):
        out[k:] += wk * x[: len(x) - k]
    return out


def respons(x: np.ndarray, p: dict) -> np.ndarray:
    z = p["lam"] * adstock(x, p["alpha"]) / p["schaal"]
    return p["beta"] * (1 - np.exp(-z)) / (1 + np.exp(-z))


def main() -> None:
    A = json.loads(ANALYSE.read_text())
    roas, param = lees_waarheid()
    df = pd.read_csv(DATA, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    werkelijk = df.copy()
    werkelijk.loc[werkelijk["date"] >= META_BREUK, "meta"] /= 1.10
    jaren = len(df) / 52.0

    # controle: de formule moet de ROAS uit het waarheidsbestand reproduceren
    for k in ("meta", "tv", "search_generic"):
        for r in ("winkel", "online"):
            p = param[(k, r)]
            bijdrage = respons(werkelijk[p["invoer"]].to_numpy(float), p).sum()
            herrekend = bijdrage / werkelijk[k].sum()
            assert abs(herrekend - roas[k][r]) < 0.03, (k, r, herrekend, roas[k][r])

    kanalen = {}
    for c, t in roas.items():
        spend_jaar = werkelijk[c].sum() / jaren
        kanalen[c] = {**t, "besteding_per_jaar": spend_jaar,
                      "bijdrage_winkel_per_jaar": t["winkel"] * spend_jaar,
                      "bijdrage_online_per_jaar": t["online"] * spend_jaar}
    # e-mail heeft geen kosten; bijdrage per jaar uit het waarheidsbestand (som online kanalen)
    tekst = WAARHEID.read_text()
    m = re.search(r"Samen leveren de online kanalen € ([\d,]+) mln winkelomzet en € ([\d,]+) mln online omzet", tekst)
    online_winkel_totaal, online_online_totaal = nl_getal(m[1]) * 1e6, nl_getal(m[2]) * 1e6
    m = re.search(r"Aandeel van de winkelomzet dat door media komt \| ([\d,]+)%", tekst)
    media_aandeel_winkel = nl_getal(m[1]) / 100
    m = re.search(r"Aandeel van de online omzet dat door media komt \| ([\d,]+)%", tekst)
    media_aandeel_online = nl_getal(m[1]) / 100

    # groepen zoals in het model: online = alle online kanalen behalve merkzoeken en affiliate
    # (die zitten niet in het model), inclusief e-mail
    betaald_online = [c for c in A["kanalen"] if c not in OFFLINE and c != "email_sends"]
    email_w = online_winkel_totaal / jaren - sum(kanalen[c]["bijdrage_winkel_per_jaar"]
                                                for c in roas if c not in OFFLINE)
    email_o = online_online_totaal / jaren - sum(kanalen[c]["bijdrage_online_per_jaar"]
                                                 for c in roas if c not in OFFLINE)
    on_w = sum(kanalen[c]["bijdrage_winkel_per_jaar"] for c in betaald_online) + email_w
    on_o = sum(kanalen[c]["bijdrage_online_per_jaar"] for c in betaald_online) + email_o
    on_spend = sum(kanalen[c]["besteding_per_jaar"] for c in betaald_online)
    pw = sum(kanalen[c]["bijdrage_winkel_per_jaar"] for c in betaald_online)
    po = sum(kanalen[c]["bijdrage_online_per_jaar"] for c in betaald_online)
    off_w = sum(kanalen[c]["bijdrage_winkel_per_jaar"] for c in OFFLINE)
    off_o = sum(kanalen[c]["bijdrage_online_per_jaar"] for c in OFFLINE)
    groepen = {
        "online": {"winkel": on_w, "online": on_o, "totaal": on_w + on_o, "aandeel_winkel": on_w / (on_w + on_o),
                   "roas_winkel_excl_email": pw / on_spend, "roas_online_excl_email": po / on_spend,
                   "roas_totaal_excl_email": (pw + po) / on_spend},
        "offline": {"winkel": off_w, "online": off_o, "totaal": off_w + off_o,
                    "aandeel_winkel": off_w / (off_w + off_o),
                    "roas_totaal": (off_w + off_o) / sum(kanalen[c]["besteding_per_jaar"] for c in OFFLINE)},
        "email": {"winkel": email_w, "online": email_o},
    }

    # budgetscenario's met de echte curves (laatste 52 weken, hele reeks geschaald)
    laatste = slice(len(df) - 52, len(df))

    def echte_bijdrage(factor: dict) -> float:
        tot = 0.0
        for c in A["budget"]["huidig_besteding"]:
            for r in ("winkel", "online"):
                p = param[(c, r)]
                x = werkelijk[p["invoer"]].to_numpy(float) * factor.get(c, 1.0)
                tot += respons(x, p)[laatste].sum()
        return tot

    basis = echte_bijdrage({})
    scenarios = []
    for s in A["budget"]["scenarios"]:
        echt = echte_bijdrage(s["factor"]) - basis
        scenarios.append({"budgetfactor": s["budgetfactor"], "vangrail": s["vangrail"],
                          "model_med": s["extra_omzet"]["med"], "model_p05": s["extra_omzet"]["p05"],
                          "model_p95": s["extra_omzet"]["p95"], "echt": echt})
    naar_rato = {k: echte_bijdrage({c: float(k) for c in A["budget"]["huidig_besteding"]}) - basis
                 for k in ("0.9", "1.1")}

    uit = {"bron": "data/demo/swiss_sense_waarheid.md", "kanalen": kanalen, "groepen": groepen,
           "media_aandeel_winkel": media_aandeel_winkel, "media_aandeel_online": media_aandeel_online,
           "budget": {"huidige_echte_bijdrage_52w": basis, "scenarios": scenarios, "naar_rato": naar_rato}}
    UIT.write_text(json.dumps(uit, indent=1))
    print(json.dumps({"groepen": groepen, "scenarios": [(s["budgetfactor"], s["vangrail"],
                      round(s["model_med"] / 1e6, 2), round(s["echt"] / 1e6, 2)) for s in scenarios],
                      "naar_rato": {k: round(v / 1e6, 2) for k, v in naar_rato.items()}}, indent=1, default=str))


if __name__ == "__main__":
    main()
