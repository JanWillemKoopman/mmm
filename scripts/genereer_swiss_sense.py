"""Genereer de synthetische Swiss Sense-dataset (oefendata, GEEN echte cijfers van Swiss Sense).

Ontwerp: docs/swiss-sense/ontwerp-dataset.md
Uitvoer:
  data/demo/swiss_sense_synthetisch.csv   de dataset (208 weken)
  data/demo/swiss_sense_waarheid.md       de werkelijke effecten (blinde toets: niet in de priors zetten)

Echte externe reeksen (CBS, KNMI) staan in data/demo/bronnen/ en worden hier alleen ingelezen.

Gebruik:
  python scripts/genereer_swiss_sense.py
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261217
START = "2022-12-19"
N_WEEKS = 208
WEEKS_PER_YEAR = 365.25 / 7

ROOT = Path(__file__).resolve().parents[1]
BRONNEN = ROOT / "data" / "demo" / "bronnen"
OUT_CSV = ROOT / "data" / "demo" / "swiss_sense_synthetisch.csv"
OUT_TRUTH = ROOT / "data" / "demo" / "swiss_sense_waarheid.md"

# --- Omvang (ontwerp §1) ---------------------------------------------------------------------
OMZET_PER_JAAR = 200e6
AANDEEL_SLAPEN = 0.85
MEDIA_INFLATIE = 0.04
RUIS_SIGMA = {"slapen": 0.05, "beddengoed": 0.07}
ONLINE_AANDEEL = {"slapen": 0.15, "beddengoed": 0.45}

# --- Kanalen (ontwerp §2) --------------------------------------------------------------------
# budget: euro per jaar (bij search_brand en affiliate volgt het budget uit de vraag)
# halfwaarde: halfwaardetijd van het naijleffect in weken; lam: verzadiging (logistic)
LAM = {"zwak": 0.5, "middel": 1.0, "sterk": 2.0}
KANALEN = {
    "tv":             dict(budget=5.60e6, roas=2.5, verzadiging="zwak",   slapen=0.90),
    "radio":          dict(budget=1.28e6, roas=1.8, verzadiging="middel", slapen=0.85),
    "online_video":   dict(budget=1.12e6, roas=1.5, verzadiging="middel", slapen=0.85),
    "meta":           dict(budget=1.92e6, roas=2.2, verzadiging="middel", slapen=0.60),
    "tiktok":         dict(budget=0.32e6, roas=0.8, verzadiging="sterk",  slapen=0.50),
    "search_brand":   dict(budget=0.48e6, roas=0.6, verzadiging="sterk",  slapen=0.75),
    "search_generic": dict(budget=1.28e6, roas=2.8, verzadiging="sterk",  slapen=0.60),
    "shopping_pmax":  dict(budget=1.28e6, roas=3.0, verzadiging="sterk",  slapen=0.30),
    "display":        dict(budget=0.80e6, roas=1.0, verzadiging="middel", slapen=0.70),
    "affiliate":      dict(budget=None,   roas=0.4, verzadiging=None,     slapen=0.40),
    "folders":        dict(budget=1.28e6, roas=2.0, verzadiging="middel", slapen=0.70),
    "pr_influencers": dict(budget=0.32e6, roas=1.5, verzadiging="middel", slapen=0.60),
    "kameo_media":    dict(budget=0.80e6, roas=0.3, verzadiging="sterk",  slapen=0.70),
}
L_MAX = 12

# --- Route naar de winkel en naar online (ontwerp §11, hoofdvraag online -> offline) ------------
# (deel van het effect dat in de winkel landt, halfwaardetijd online-route, halfwaardetijd winkel-route)
ROUTE = {
    "tv":             (0.88, 2, 4),
    "radio":          (0.85, 1, 2),
    "online_video":   (0.80, 1, 3),
    "meta":           (0.70, 0, 2),
    "tiktok":         (0.60, 0, 2),
    "search_brand":   (0.75, 0, 1),
    "search_generic": (0.65, 0, 2),
    "shopping_pmax":  (0.35, 0, 1),
    "display":        (0.60, 0, 2),
    "affiliate":      (0.10, 0, 0),
    "folders":        (0.90, 0, 1),
    "pr_influencers": (0.70, 1, 2),
    "kameo_media":    (0.60, 0, 1),
    "email_sends":    (0.50, 0, 1),
}
OFFLINE_KANALEN = {"tv", "radio", "folders"}
BASIS_ONLINE = {"slapen": 0.12, "beddengoed": 0.40}   # deel van de basisomzet dat online valt

# Klantreis: de winkelbijdrage van online kanalen loopt deels via afspraken
WAARDE_PER_AFSPRAAK = 900.0          # gemiddelde winkelomzet per afspraak (incl. wie niets koopt)
AANDEEL_VIA_AFSPRAAK = 0.40          # van de winkelbijdrage van online kanalen
BASIS_VIA_AFSPRAAK = 0.30            # van de basis-winkelomzet slapen
OPKOMST_AFSPRAAK = 0.85
BON_WINKEL, CONVERSIE_BINNENLOPER = 1_650.0, 0.30

# Proef (geo-holdout): Meta uit in 20% van de regio's, 6 weken in het voorjaar van 2025
PROEF_START = pd.Timestamp("2025-04-07")
PROEF_EINDE = pd.Timestamp("2025-05-12")
PROEF_REGIO_AANDEEL = 0.20
PROEF_NAWEKEN = 4
PROEF_RUIS, PROEF_SE = 0.12, 0.25
OUT_EXP = ROOT / "data" / "demo" / "swiss_sense_experimenten.csv"

# --- Data en momenten -------------------------------------------------------------------------
TIKTOK_START = pd.Timestamp("2024-03-04")
KAMEO_START = pd.Timestamp("2025-11-03")
META_MEETBREUK = pd.Timestamp("2024-06-03")   # vanaf hier rapporteert meta 10% hogere kosten
META_MEETBREUK_FACTOR = 1.10
PIEK_WEEK = pd.Timestamp("2025-06-16")        # onverklaarde piek: +25% omzet slapen
PIEK_FACTOR = 1.25
FOLDERS_ONTBREKEND = [pd.Timestamp(d) for d in ("2024-02-12", "2024-02-19", "2024-10-07")]
DEPT_CAMPAGNE_START = pd.Timestamp("2023-05-08")  # echte startdatum merkcampagne 2023 [B8]
WINKELS_START = 70
WINKELOPENINGEN = [  # data zijn aannames rond de bekende openingen [B7]
    (pd.Timestamp("2025-12-08"), "Maastricht"),
    (pd.Timestamp("2026-01-12"), "Assen"),
    (pd.Timestamp("2026-01-26"), "Emmen"),
    (pd.Timestamp("2026-05-11"), "nieuwe winkel (aanname)"),
]
BLACK_FRIDAY = {2022: date(2022, 11, 25), 2023: date(2023, 11, 24), 2024: date(2024, 11, 29),
                2025: date(2025, 11, 28), 2026: date(2026, 11, 27)}

# Zomervakantie per regio (benadering, niet nagekeken) en kerstvakantie (alle regio's).
ZOMERVAKANTIE = {
    2023: [("2023-07-22", "2023-09-03"), ("2023-07-15", "2023-08-27"), ("2023-07-08", "2023-08-20")],
    2024: [("2024-07-20", "2024-09-01"), ("2024-07-13", "2024-08-25"), ("2024-07-06", "2024-08-18")],
    2025: [("2025-07-12", "2025-08-24"), ("2025-07-19", "2025-08-31"), ("2025-07-05", "2025-08-17")],
    2026: [("2026-07-04", "2026-08-16"), ("2026-07-18", "2026-08-30"), ("2026-07-11", "2026-08-23")],
}
KERSTVAKANTIE = [("2022-12-24", "2023-01-08"), ("2023-12-23", "2024-01-07"),
                 ("2024-12-21", "2025-01-05"), ("2025-12-20", "2026-01-04"),
                 ("2026-12-19", "2027-01-03")]

# Google Trends: zoekinteresse in "swiss sense", Nederland, per maand (aangeleverd door de gebruiker,
# 17-12-2026). Seizoen en jaarniveau van de omzet volgen deze reeks (ontwerp §12).
TRENDS = BRONNEN / "google_trends_swiss_sense_nl.csv"
TRENDS_NIVEAU_ELASTICITEIT = 0.5   # omzet beweegt half zo sterk mee met het jaarniveau van de zoekinteresse
# Correctie per kalendermaand (jan..dec), zodat de totale omzet (basis + media) per maand het
# Trends-patroon volgt. Media dempen het seizoen iets; deze factoren zijn in twee rondes bepaald
# door de maandomzet naast Trends te leggen (zie ontwerp §12).
SEIZOEN_CORRECTIE = [1.084, 1.003, 0.934, 0.98, 1.045, 0.889, 1.073, 1.069, 0.891, 0.953, 1.121, 0.867]

# Oorspronkelijk seizoen per maand (ontwerp §3, aanname A13). Wordt alleen nog gebruikt voor het
# verschil tussen beddengoed en slapen; de vorm zelf komt uit Google Trends.
SEIZOEN = {
    "slapen":     [1.15, 0.97, 1.08, 1.05, 0.95, 0.88, 0.85, 0.92, 1.05, 1.08, 1.10, 0.92],
    "beddengoed": [1.05, 0.92, 0.98, 0.95, 0.90, 0.85, 0.85, 0.92, 1.05, 1.12, 1.15, 1.20],
}

# Effecten van acties en externe factoren (ontwerp §3)
EFFECT = dict(
    korting_basis_per_punt=0.005,     # +0,5% per procentpunt boven 30%
    extra_korting_per_punt=0.015,     # +1,5% per procentpunt extra korting
    black_friday_week=0.15,           # +15% bovenop
    winkel=0.011,                     # +1,1% per winkel, opbouw over 8 weken
    consumentenvertrouwen=0.003,      # +0,3% per punt (t.o.v. het gemiddelde in de periode)
    prijs_elasticiteit_omzet=0.5,     # omzet ~ (prijsindex)^0,5
    temperatuur_boven_20=-0.004,      # -0,4% per graad boven 20 °C
    feestdag_week=-0.03,
    schoolvakantie=-0.08,             # bij aandeel 1 (alle regio's vrij)
    salarisweek=0.02,
    concurrent_per_punt_boven_100=-0.0007,
    email_per_100k_in_actieweek=12_000.0,  # euro omzet per 100.000 mails, alleen in actieweken
)
EMAIL_SLAPEN = 0.40


# ============================================================================================
def pasen(jaar: int) -> date:
    a = jaar % 19
    b, c = divmod(jaar, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    maand, dag = divmod(h + l_ - 7 * m + 114, 31)
    return date(jaar, maand, dag + 1)


def feestdagen(jaar: int) -> set[date]:
    p = pasen(jaar)
    koningsdag = date(jaar, 4, 27)
    if koningsdag.weekday() == 6:
        koningsdag = date(jaar, 4, 26)
    return {date(jaar, 1, 1), p, p + timedelta(1), koningsdag, p + timedelta(39),
            p + timedelta(49), p + timedelta(50), date(jaar, 12, 25), date(jaar, 12, 26)}


def dagen_van(week: pd.Timestamp) -> list[date]:
    return [(week + pd.Timedelta(days=i)).date() for i in range(7)]


def binnen(d: date, van: str, tot: str) -> bool:
    return date.fromisoformat(van) <= d <= date.fromisoformat(tot)


def seizoen_factor(weeks: pd.DatetimeIndex, maandwaarden: list[float]) -> np.ndarray:
    """Periodieke lineaire interpolatie tussen de midden van de maanden."""
    mid = np.array([15 + 30.44 * i for i in range(12)])
    x = np.concatenate([mid - 365.25, mid, mid + 365.25])
    y = np.tile(maandwaarden, 3)
    doy = np.array([(w + pd.Timedelta(days=3)).day_of_year for w in weeks], dtype=float)
    return np.interp(doy, x, y)


def adstock(x: np.ndarray, halfwaarde: float) -> np.ndarray:
    """Geometrisch naijleffect, genormaliseerd (gewichten tellen op tot 1), l_max weken."""
    if halfwaarde <= 0:
        return x.astype(float).copy()
    alpha = 0.5 ** (1.0 / halfwaarde)
    w = alpha ** np.arange(L_MAX)
    w = w / w.sum()
    out = np.zeros(len(x))
    for k, wk in enumerate(w):
        out[k:] += wk * x[: len(x) - k]
    return out


def logistic(x: np.ndarray, lam: float) -> np.ndarray:
    return (1 - np.exp(-lam * x)) / (1 + np.exp(-lam * x))


def trends_naar_weken(weeks: pd.DatetimeIndex) -> np.ndarray:
    """Maandreeks Google Trends -> week, lineair geïnterpoleerd tussen de midden van de maanden."""
    t = pd.read_csv(TRENDS)
    t.columns = ["maand", "index"]
    t["maand"] = pd.to_datetime(t["maand"])
    mid = (t["maand"] + pd.Timedelta(days=14)).map(pd.Timestamp.toordinal).to_numpy(float)
    x = np.array([(w + pd.Timedelta(days=3)).toordinal() for w in weeks], dtype=float)
    return np.interp(x, mid, t["index"].to_numpy(float))


def maandreeks_naar_weken(weeks: pd.DatetimeIndex, pad: Path, kolom: str) -> np.ndarray:
    df = pd.read_csv(pad)
    df["maand"] = pd.PeriodIndex(
        [f"{p[:4]}-{p[6:8]}" for p in df["periode"]], freq="M")
    reeks = df.set_index("maand")[kolom]
    maanden = pd.PeriodIndex([(w + pd.Timedelta(days=3)).to_period("M") for w in weeks])
    # ontbrekende laatste maand(en): laatst bekende waarde doortrekken
    volledig = reeks.reindex(pd.period_range(reeks.index.min(), maanden.max(), freq="M")).ffill()
    return volledig.reindex(maanden).to_numpy(dtype=float)


# ============================================================================================
def main() -> None:
    rng = np.random.default_rng(SEED)
    weeks = pd.date_range(START, periods=N_WEEKS, freq="W-MON")
    n = len(weeks)
    jaren = np.arange(n) / WEEKS_PER_YEAR
    # Google Trends: seizoen (binnen het jaar) en jaarniveau (tussen de jaren)
    trends = trends_naar_weken(weeks)
    jaar_van = np.array([(w + pd.Timedelta(days=3)).year for w in weeks])
    jaargem = {j: trends[jaar_van == j].mean() for j in set(jaar_van)}
    # jaarniveau vloeiend: interpolatie tussen de midden van de jaren
    jm = sorted(j for j in jaargem if (jaar_van == j).sum() >= 26)
    xj = np.array([pd.Timestamp(j, 7, 1).toordinal() for j in jm], float)
    xw = np.array([w.toordinal() for w in weeks], float)
    trends_niveau = np.interp(xw, xj, [jaargem[j] for j in jm])
    trends_seizoen = trends / trends_niveau
    groei = (trends_niveau / trends_niveau.mean()) ** TRENDS_NIVEAU_ELASTICITEIT
    media_infl = (1 + MEDIA_INFLATIE) ** jaren

    # ---- Kalender ---------------------------------------------------------------------------
    alle_feestdagen = set().union(*(feestdagen(j) for j in range(2022, 2028)))
    feestdag_week = np.array([int(any(d in alle_feestdagen for d in dagen_van(w))) for w in weeks])
    salarisweek = np.array([int(any(d.day == 25 for d in dagen_van(w))) for w in weeks])
    bf_dagen = set(BLACK_FRIDAY.values())
    black_friday_week = np.array([int(any(d in bf_dagen for d in dagen_van(w))) for w in weeks])
    kameo_live = (weeks >= KAMEO_START).astype(int)

    vakantie = np.zeros(n)
    for i, w in enumerate(weeks):
        dagen = dagen_van(w)
        vrij = 0
        for d in dagen:
            regios = ZOMERVAKANTIE.get(d.year, [])
            in_kerst = any(binnen(d, a, b) for a, b in KERSTVAKANTIE)
            vrij += 3 if in_kerst else sum(binnen(d, a, b) for a, b in regios)
        vakantie[i] = vrij / 21

    # ---- Acties -----------------------------------------------------------------------------
    bf_idx = np.flatnonzero(black_friday_week)
    extra_actie = np.array(["geen"] * n, dtype=object)
    extra_korting = np.zeros(n)
    for i, w in enumerate(weeks):
        m, d = w.month, w.day
        if (m == 1 and d <= 25) or (m == 12 and d >= 29):
            extra_actie[i], extra_korting[i] = "januarisale", 10
        elif m == 12 and 19 <= d <= 28:
            extra_actie[i], extra_korting[i] = "eindejaar", 8
        elif (m == 3 and 9 <= d <= 29):
            extra_actie[i], extra_korting[i] = "voorjaar", 8
        elif (m == 7 and d >= 20) or (m == 8 and d <= 24):
            extra_actie[i], extra_korting[i] = "zomer", 8
        elif (m == 9 and d >= 21) or (m == 10 and d <= 11):
            extra_actie[i], extra_korting[i] = "najaar", 8
    for i in bf_idx:
        for j, k in ((i - 1, 10), (i, 20), (i + 1, 10)):
            if 0 <= j < n:
                extra_actie[j], extra_korting[j] = "black_friday", k
    for jaar in sorted(set(weeks.year)):
        kandidaten = [i for i in range(n) if weeks[i].year == jaar and extra_actie[i] == "geen"]
        aantal = 4 if len(kandidaten) > 20 else 0
        for i in rng.choice(kandidaten, size=aantal, replace=False) if aantal else []:
            extra_actie[i], extra_korting[i] = "koopavond", 2
    is_actie = extra_actie != "geen"
    grote_actie = np.isin(extra_actie, ["januarisale", "voorjaar", "najaar", "black_friday"])

    korting_basis = np.zeros(n)
    niveau = 40
    for i in range(n):
        if i % 6 == 0:
            niveau = int(np.clip(niveau + rng.choice([-10, -5, 0, 0, 5, 10]), 30, 50))
        korting_basis[i] = niveau

    # ---- Winkels ----------------------------------------------------------------------------
    winkels = np.full(n, WINKELS_START, dtype=int)
    winkels_effectief = np.full(n, float(WINKELS_START))
    for datum, _ in WINKELOPENINGEN:
        weken_open = (weeks - datum).days / 7
        winkels += (weken_open >= 0).astype(int)
        winkels_effectief += np.clip(weken_open / 8, 0, 1)

    # ---- Echte externe reeksen --------------------------------------------------------------
    cv = maandreeks_naar_weken(weeks, BRONNEN / "cbs_83693NED_consumentenvertrouwen.csv",
                               "gunstige_tijd_grote_aankopen")
    cpi = maandreeks_naar_weken(weeks, BRONNEN / "cbs_86141NED_cpi_meubelen_voor_het_huis.csv",
                                "cpi_2025_100")
    knmi = pd.read_csv(BRONNEN / "knmi_260_debilt_daggemiddelde_temperatuur.csv",
                       dtype={"datum": str})
    knmi["datum"] = pd.to_datetime(knmi["datum"], format="%Y%m%d")
    temp = np.array([knmi.loc[(knmi.datum >= w) & (knmi.datum < w + pd.Timedelta(days=7)),
                              "tg_graden"].mean() for w in weeks])

    # ---- Concurrentie (synthetisch) ---------------------------------------------------------
    concurrent = 100 + rng.normal(0, 3, n)
    for jaar in sorted(set(weeks.year)):
        idx = [i for i in range(n) if weeks[i].year == jaar]
        for _ in range(4 if len(idx) > 20 else 0):
            start = rng.choice(idx[:-6])
            lengte = int(rng.integers(4, 7))
            concurrent[start:start + lengte] += rng.uniform(20, 35)

    # ---- Basis (zonder media) ---------------------------------------------------------------
    kalender_actie = (
        np.exp(EFFECT["temperatuur_boven_20"] * np.clip(temp - 20, 0, None))
        * (1 + EFFECT["feestdag_week"] * feestdag_week)
        * (1 + EFFECT["schoolvakantie"] * vakantie)
        * (1 + EFFECT["salarisweek"] * salarisweek)
        * np.exp(EFFECT["korting_basis_per_punt"] * (korting_basis - 30))
        * np.exp(EFFECT["extra_korting_per_punt"] * extra_korting)
        * (1 + EFFECT["black_friday_week"] * black_friday_week)
    )
    # De zoekinteresse bevat de acties al. Deel per kalendermaand het gemiddelde actie- en
    # kalendereffect eruit, zodat basis x acties per maand weer het Trends-patroon geeft.
    maand_sleutel = np.array([f"{(w + pd.Timedelta(days=3)):%Y-%m}" for w in weeks])
    maandgem_ka = pd.Series(kalender_actie).groupby(maand_sleutel).transform("mean").to_numpy()
    maand_nr = np.array([(w + pd.Timedelta(days=3)).month for w in weeks])
    seizoen_trends = trends_seizoen / maandgem_ka * np.array(SEIZOEN_CORRECTIE)[maand_nr - 1]
    oud = {p: seizoen_factor(weeks, SEIZOEN[p]) for p in SEIZOEN}
    seizoen = {"slapen": seizoen_trends,
               "beddengoed": seizoen_trends * oud["beddengoed"] / oud["slapen"]}
    seizoen["beddengoed"] *= seizoen["slapen"].mean() / seizoen["beddengoed"].mean()
    gemeenschappelijk = (
        groei
        * (1 + EFFECT["winkel"] * (winkels_effectief - WINKELS_START))
        * np.exp(EFFECT["consumentenvertrouwen"] * (cv - cv.mean()))
        * (cpi / cpi[0]) ** EFFECT["prijs_elasticiteit_omzet"]
        * (1 + EFFECT["concurrent_per_punt_boven_100"] * np.clip(concurrent - 100, 0, None))
        * kalender_actie
    )
    vorm = {p: seizoen[p] * gemeenschappelijk for p in SEIZOEN}

    # ---- Mediaplanning ----------------------------------------------------------------------
    def ruis(lo=0.85, hi=1.15):
        return rng.uniform(lo, hi, n)

    def budgetniveau(stap=6, sd=0.18):
        """Budget dat per blok van een paar weken verschuift, zoals in echte mediaplannen."""
        lv = np.ones(n)
        niveau_ = 1.0
        for i in range(n):
            if i % stap == 0:
                niveau_ = float(np.clip(niveau_ * np.exp(rng.normal(0, sd)), 0.6, 1.6))
            lv[i] = niveau_
        return lv

    def golven(starts_lengtes):
        p = np.zeros(n)
        for start, lengte in starts_lengtes:
            i0 = int(np.searchsorted(weeks, start))
            for k in range(lengte):
                if i0 + k < n:
                    vorm_k = 1.2 if k == 0 else (0.8 if k == lengte - 1 else 1.0)
                    p[i0 + k] = max(p[i0 + k], vorm_k)
        return p

    def maandag_rond(jaar, maand, dag, jitter=1):
        d = pd.Timestamp(jaar, maand, dag)
        d = d - pd.Timedelta(days=d.weekday())
        return d + pd.Timedelta(weeks=int(rng.integers(-jitter, jitter + 1)))

    tv_golven = [(pd.Timestamp("2022-12-19"), 2)]
    for jaar in (2023, 2024, 2025, 2026):
        bf = pd.Timestamp(BLACK_FRIDAY[jaar])
        bf_maandag = bf - pd.Timedelta(days=bf.weekday())
        tv_golven += [
            (maandag_rond(jaar, 1, 2, 0), 4),
            (maandag_rond(jaar, 3, 2), 5),
            ((DEPT_CAMPAGNE_START, 6) if jaar == 2023 else (maandag_rond(jaar, 5, 18), 3)),
            (maandag_rond(jaar, 8, 17), 5),
            (bf_maandag - pd.Timedelta(weeks=2), 3),
        ]
    tv_patroon = golven(tv_golven) * ruis()

    radio_eigen = []
    for jaar in (2023, 2024, 2025, 2026):
        radio_eigen += [(maandag_rond(jaar, 7, 27, 0), 2), (maandag_rond(jaar, 12, 21, 0), 1)]
    radio_patroon = np.maximum(golven(tv_golven) * (rng.uniform(0, 1, n) > 0.12),
                               golven(radio_eigen)) * ruis()
    ov_eigen = []
    for jaar in (2023, 2024, 2025, 2026):
        ov_eigen += [(maandag_rond(jaar, 7, 6, 1), 3), (maandag_rond(jaar, 10, 19, 1), 3)]
    online_video_patroon = (np.where(tv_patroon > 0, 1.0, 0.35) * budgetniveau(8, 0.25)
                            + 0.9 * golven(ov_eigen)) * ruis(0.7, 1.3)
    meta_patroon = ((1 + 0.5 * grote_actie * rng.uniform(0.3, 1.2, n)
                     + 0.25 * (is_actie & ~grote_actie)) * budgetniveau(5, 0.2) * ruis(0.8, 1.2))
    tiktok_golven = []
    for jaar in (2024, 2025, 2026):
        bf = pd.Timestamp(BLACK_FRIDAY[jaar])
        tiktok_golven += [(maandag_rond(jaar, 3, 9, 0), 4), (maandag_rond(jaar, 7, 27, 0), 4),
                          (maandag_rond(jaar, 9, 21, 0), 4),
                          (bf - pd.Timedelta(days=bf.weekday() + 7), 3)]
    tiktok_patroon = golven(tiktok_golven) * (weeks >= TIKTOK_START) * ruis()
    seizoen_mix = 0.5 * seizoen["slapen"] + 0.5 * seizoen["beddengoed"]
    search_generic_patroon = (seizoen["slapen"] * (1 + 0.15 * is_actie) * budgetniveau(13, 0.15)
                              * ruis(0.85, 1.15))
    shopping_patroon = seizoen_mix * (1 + 0.2 * is_actie) * budgetniveau(9, 0.2) * ruis(0.85, 1.15)
    display_losse_golven = (rng.uniform(0, 1, n) < 0.12) * rng.uniform(0.5, 1.2, n)
    display_patroon = ((0.3 + is_actie * rng.uniform(0.2, 1.2, n) * (rng.uniform(0, 1, n) > 0.25)
                        + display_losse_golven) * ruis())
    folders_patroon = (1 + 0.8 * grote_actie) * ruis(0.9, 1.1)
    for jaar in (2023, 2024, 2025, 2026):
        zomer = [i for i in range(n) if weeks[i].year == jaar and weeks[i].month in (7, 8)
                 and extra_actie[i] == "geen"]
        folders_patroon[rng.choice(zomer, size=min(3, len(zomer)), replace=False)] = 0
    pr_golven = []
    for jaar in (2023, 2024, 2025, 2026):
        for maand in sorted(rng.choice(range(2, 12), size=int(rng.integers(3, 5)), replace=False)):
            pr_golven.append((maandag_rond(jaar, int(maand), 10, 0), 2))
    pr_patroon = golven(pr_golven) * ruis()
    kameo_patroon = np.where(weeks >= KAMEO_START,
                             np.where(weeks < KAMEO_START + pd.Timedelta(weeks=4), 1.5, 1.0), 0)
    kameo_patroon = kameo_patroon * ruis(0.9, 1.1)

    patronen = dict(tv=tv_patroon, radio=radio_patroon, online_video=online_video_patroon,
                    meta=meta_patroon, tiktok=tiktok_patroon,
                    search_generic=search_generic_patroon, shopping_pmax=shopping_patroon,
                    display=display_patroon, folders=folders_patroon,
                    pr_influencers=pr_patroon, kameo_media=kameo_patroon)
    starts = dict(tiktok=TIKTOK_START, kameo_media=KAMEO_START)

    spend = {}
    for kanaal, patroon in patronen.items():
        actief = weeks >= starts.get(kanaal, weeks[0])
        p = patroon * media_infl
        doel = KANALEN[kanaal]["budget"] * actief.sum() / WEEKS_PER_YEAR
        spend[kanaal] = p * doel / p.sum()

    # ---- TV-bereik en merkzoeken ------------------------------------------------------------
    seizoen_tvprijs = np.where(np.isin(weeks.month, [10, 11, 12]), 1.25,
                               np.where(np.isin(weeks.month, [6, 7, 8]), 0.85, 1.0))
    cpp_tv = 1_500 * media_infl * seizoen_tvprijs * rng.uniform(0.92, 1.08, n)
    tv_grp = spend["tv"] / cpp_tv
    tv_grp_ad = adstock(tv_grp, ROUTE["tv"][2])
    tv_factor = 1 + 0.6 * tv_grp_ad / tv_grp_ad[tv_grp_ad > 0].mean()
    tv_factor_maand = pd.Series(tv_factor).groupby(maand_sleutel).transform("mean").to_numpy()
    merkzoek = (60_000 * trends / trends.mean() * tv_factor / tv_factor_maand
                * rng.lognormal(0, 0.05, n))
    brand_klikken = 0.35 * merkzoek
    cpc_brand_ruw = 0.25 * media_infl * rng.uniform(0.95, 1.05, n)
    schaal = KANALEN["search_brand"]["budget"] * n / WEEKS_PER_YEAR / (brand_klikken * cpc_brand_ruw).sum()
    spend["search_brand"] = brand_klikken * cpc_brand_ruw * schaal

    # ---- Proef: Meta 20% lager in de testweken (testregio's uit) ------------------------------
    proef = (weeks >= PROEF_START) & (weeks <= PROEF_EINDE)
    meta_zonder_proef = spend["meta"].copy()
    spend["meta"] = np.where(proef, spend["meta"] * (1 - PROEF_REGIO_AANDEEL), spend["meta"])

    # ---- Bijdrage per kanaal en per route (werkelijk effect) --------------------------------
    ROUTES = ("winkel", "online")
    bijdrage = {}   # (kanaal, route) -> reeks
    techniek = {}   # (kanaal, route) -> parameters

    def route_param(kanaal, route):
        w, h_on, h_wi = ROUTE[kanaal]
        return (w if route == "winkel" else 1 - w), (h_wi if route == "winkel" else h_on)

    for kanaal, cfg in KANALEN.items():
        if kanaal == "affiliate":
            continue
        invoer = tv_grp if kanaal == "tv" else spend[kanaal]
        lam = LAM[cfg["verzadiging"]]
        for route in ROUTES:
            deel, h = route_param(kanaal, route)
            ad = adstock(invoer, h)
            schaal_x = ad[ad > 0].mean()
            f = logistic(ad / schaal_x, lam)
            beta = cfg["roas"] * deel * spend[kanaal].sum() / f.sum()
            bijdrage[(kanaal, route)] = beta * f
            techniek[(kanaal, route)] = dict(alpha=0.5 ** (1 / h) if h else 0.0, halfwaarde=h,
                                             lam=lam, schaal_x=schaal_x, beta=beta,
                                             invoer="tv_grp" if kanaal == "tv" else kanaal)

    extra_mail = (rng.uniform(0, 1, n) < 0.35) * rng.uniform(100_000, 300_000, n)
    email = (250_000 + extra_mail
             + grote_actie * (rng.uniform(0, 1, n) > 0.3) * rng.uniform(100_000, 250_000, n)) \
        * (1.05 ** jaren) * rng.uniform(0.9, 1.1, n)
    email = np.round(email)
    email_basis = EFFECT["email_per_100k_in_actieweek"] * email / 100_000 * is_actie
    for route in ROUTES:
        deel, h = route_param("email_sends", route)
        reeks = adstock(email_basis, h)
        bijdrage[("email_sends", route)] = reeks * deel * email_basis.sum() / reeks.sum()
        techniek[("email_sends", route)] = dict(alpha=0.5 ** (1 / h) if h else 0.0, halfwaarde=h,
                                                lam=None, schaal_x=None, beta=None, invoer="email_sends")

    def aandeel_slapen(kanaal):
        return EMAIL_SLAPEN if kanaal == "email_sends" else KANALEN[kanaal]["slapen"]

    def media_cel(lijn, route, kanalen=None):
        tot = np.zeros(n)
        for (kanaal, r), b in bijdrage.items():
            if r != route or (kanalen is not None and kanaal not in kanalen):
                continue
            s_ = aandeel_slapen(kanaal)
            tot += b * (s_ if lijn == "slapen" else 1 - s_)
        return tot

    # ---- Basisniveau kalibreren zodat de omzet gemiddeld 200 mln per jaar is -----------------
    doel_week = OMZET_PER_JAAR / WEEKS_PER_YEAR
    doel = {"slapen": AANDEEL_SLAPEN * doel_week, "beddengoed": (1 - AANDEEL_SLAPEN) * doel_week}
    media_lijn_voor = {p: media_cel(p, "winkel") + media_cel(p, "online") for p in SEIZOEN}
    basisniveau = {p: (doel[p] * n - media_lijn_voor[p].sum()) / vorm[p].sum() for p in SEIZOEN}
    basis = {p: basisniveau[p] * vorm[p] for p in SEIZOEN}

    koopavond = extra_actie == "koopavond"
    basis_online_deel = {p: np.clip(BASIS_ONLINE[p] + 0.05 * koopavond + rng.normal(0, 0.01, n), 0, 1)
                         for p in SEIZOEN}
    basis_cel = {(p, "online"): basis[p] * basis_online_deel[p] for p in SEIZOEN}
    basis_cel.update({(p, "winkel"): basis[p] * (1 - basis_online_deel[p]) for p in SEIZOEN})

    ruisfactor = {(p, r): np.exp(rng.normal(0, RUIS_SIGMA[p], n) - RUIS_SIGMA[p] ** 2 / 2)
                  for p in SEIZOEN for r in ROUTES}
    omzet_cel = {(p, r): (basis_cel[(p, r)] + media_cel(p, r)) * ruisfactor[(p, r)]
                 for p in SEIZOEN for r in ROUTES}
    piek_i = int(np.searchsorted(weeks, PIEK_WEEK))
    omzet_cel[("slapen", "winkel")][piek_i] *= PIEK_FACTOR

    # ---- Affiliate: kosten volgen de online omzet --------------------------------------------
    omzet_online_voor = sum(omzet_cel[(p, "online")] for p in SEIZOEN)
    affiliate_omzet = 0.10 * omzet_online_voor * rng.lognormal(0, 0.05, n)
    spend["affiliate"] = 0.07 * affiliate_omzet
    for route in ROUTES:
        deel, _ = route_param("affiliate", route)
        bijdrage[("affiliate", route)] = KANALEN["affiliate"]["roas"] * deel * spend["affiliate"]
        techniek[("affiliate", route)] = dict(alpha=0.0, halfwaarde=0, lam=None, schaal_x=None,
                                              beta=KANALEN["affiliate"]["roas"] * deel, invoer="affiliate")
        for p in SEIZOEN:
            s_ = KANALEN["affiliate"]["slapen"]
            extra = bijdrage[("affiliate", route)] * (s_ if p == "slapen" else 1 - s_)
            omzet_cel[(p, route)] = omzet_cel[(p, route)] + extra * ruisfactor[(p, route)]

    omzet = {p: omzet_cel[(p, "winkel")] + omzet_cel[(p, "online")] for p in SEIZOEN}
    omzet_winkel = omzet_cel[("slapen", "winkel")] + omzet_cel[("beddengoed", "winkel")]
    omzet_online = omzet_cel[("slapen", "online")] + omzet_cel[("beddengoed", "online")]
    omzet_totaal = omzet_winkel + omzet_online
    media_route = {r: sum(media_cel(p, r) for p in SEIZOEN) for r in ROUTES}
    basis_route = {r: sum(basis_cel[(p, r)] for p in SEIZOEN) for r in ROUTES}

    # ---- Proef: wat leverde Meta op in de testregio's (gemeten, met onzekerheid) -------------
    lam_meta = LAM[KANALEN["meta"]["verzadiging"]]
    proef_venster = proef | ((weeks > PROEF_EINDE)
                             & (weeks <= PROEF_EINDE + pd.Timedelta(weeks=PROEF_NAWEKEN)))
    proef_uitkomst = {}
    for route in ROUTES:
        t = techniek[("meta", route)]
        vol = t["beta"] * logistic(adstock(meta_zonder_proef, t["halfwaarde"]) / t["schaal_x"], lam_meta)
        verschil = (vol - bijdrage[("meta", route)])[proef_venster].sum()
        proef_uitkomst[route] = verschil
    proef_uitkomst["totaal"] = proef_uitkomst["winkel"] + proef_uitkomst["online"]

    # ---- Bereik en tussenstappen ------------------------------------------------------------
    def bereik(kanaal, prijs_per_eenheid, per=1.0):
        return spend[kanaal] / (prijs_per_eenheid * media_infl * rng.uniform(0.92, 1.08, n)) * per

    radio_grp = bereik("radio", 450)
    ov_impr = bereik("online_video", 12, 1000)
    meta_impr = bereik("meta", 7, 1000)
    tiktok_impr = bereik("tiktok", 5, 1000)
    display_impr = bereik("display", 3, 1000)
    folders_oplage = bereik("folders", 55, 1000)
    generic_klikken = bereik("search_generic", 0.90)
    shopping_klikken = bereik("shopping_pmax", 0.70)

    website = ((180_000 * seizoen_mix * groei + 0.6 * merkzoek + generic_klikken
                + shopping_klikken + 0.004 * meta_impr + 0.001 * display_impr
                + 0.002 * ov_impr + 0.002 * tiktok_impr + 0.03 * email)
               * rng.lognormal(0, 0.04, n))

    online_kanalen = [k for k in ROUTE if k not in OFFLINE_KANALEN]
    online_naar_winkel = sum(bijdrage[(k, "winkel")] for k in online_kanalen)
    afspraken_extra = AANDEEL_VIA_AFSPRAAK * online_naar_winkel / WAARDE_PER_AFSPRAAK
    basis_winkel_slapen = basis_cel[("slapen", "winkel")]
    afspraken_basis = BASIS_VIA_AFSPRAAK * basis_winkel_slapen / WAARDE_PER_AFSPRAAK
    afspraken_echt = afspraken_basis + afspraken_extra
    afspraken = afspraken_echt * rng.lognormal(0, 0.05, n)
    binnenloop_omzet = np.clip(omzet_winkel - afspraken_echt * WAARDE_PER_AFSPRAAK,
                               0.1 * omzet_winkel, None)
    winkelbezoek = ((OPKOMST_AFSPRAAK * afspraken_echt
                     + binnenloop_omzet / (BON_WINKEL * CONVERSIE_BINNENLOPER))
                    * rng.lognormal(0, 0.04, n))

    # ---- Wat de platforms zelf rapporteren (alleen online, eigen toerekening) ----------------
    basis_online_tot = basis_route["online"]
    platform = {
        "meta_platform_omzet": (bijdrage[("meta", "online")]
                                + 0.05 * basis_online_tot * spend["meta"] / spend["meta"].mean())
        * rng.lognormal(0, 0.10, n),
        "google_search_brand_platform_omzet": (bijdrage[("search_brand", "online")]
                                               + 0.30 * basis_online_tot * brand_klikken / brand_klikken.mean())
        * rng.lognormal(0, 0.08, n),
        "google_search_generic_platform_omzet": (1.2 * bijdrage[("search_generic", "online")]
                                                 + 0.03 * basis_online_tot * spend["search_generic"]
                                                 / spend["search_generic"].mean())
        * rng.lognormal(0, 0.10, n),
        "google_shopping_platform_omzet": (1.3 * bijdrage[("shopping_pmax", "online")]
                                           + 0.04 * basis_online_tot * spend["shopping_pmax"]
                                           / spend["shopping_pmax"].mean())
        * rng.lognormal(0, 0.10, n),
    }

    # ---- Gerapporteerde kolommen (met meetbreuk en ontbrekende weken) -----------------------
    gerapporteerd = {k: v.copy() for k, v in spend.items()}
    gerapporteerd["meta"] = np.where(weeks >= META_MEETBREUK,
                                     spend["meta"] * META_MEETBREUK_FACTOR, spend["meta"])
    folders_gerapp = gerapporteerd["folders"].astype(float)
    folders_gerapp[np.isin(weeks, FOLDERS_ONTBREKEND)] = np.nan
    gerapporteerd["folders"] = folders_gerapp
    folders_oplage = np.where(np.isnan(folders_gerapp), np.nan, folders_oplage)

    # ---- Proef als meting, in de eenheden van de dataset ------------------------------------
    rng_proef = np.random.default_rng(SEED + 1)
    meetfout = 1 + rng_proef.normal(0, PROEF_RUIS)
    meta_rap_vol = np.where(weeks >= META_MEETBREUK, meta_zonder_proef * META_MEETBREUK_FACTOR,
                            meta_zonder_proef)
    n_test = int(proef.sum())
    exp = pd.DataFrame([{
        "kanaal": "meta",
        "ontwerp": "geo_holdout",
        "start": PROEF_START.date().isoformat(),
        "einde": PROEF_EINDE.date().isoformat(),
        "regio_aandeel_zonder_meta": PROEF_REGIO_AANDEEL,
        "uitkomstmaat": maat,
        "besteding_per_week_tijdens_test": round(float(gerapporteerd["meta"][proef].mean()), 2),
        "extra_besteding_per_week_zonder_holdout": round(float(
            (meta_rap_vol - gerapporteerd["meta"])[proef].mean()), 2),
        "gemeten_extra_omzet_per_testweek": round(float(proef_uitkomst[route] / n_test * meetfout), 0),
        "standaardfout_per_testweek": round(float(abs(proef_uitkomst[route]) / n_test * PROEF_SE), 0),
        "toelichting": "Extra omzet door Meta in de testregio's, gemeten over de 6 testweken plus "
                       f"{PROEF_NAWEKEN} naweken, gedeeld door het aantal testweken.",
    } for maat, route in (("omzet_winkel", "winkel"), ("omzet_online", "online"), ("omzet", "totaal"))])
    exp.to_csv(OUT_EXP, index=False)

    r0 = lambda x: np.round(x, 0)  # noqa: E731
    df = pd.DataFrame({
        "date": weeks.strftime("%Y-%m-%d"),
        "omzet": r0(omzet_totaal),
        "omzet_slapen": r0(omzet["slapen"]),
        "omzet_beddengoed": r0(omzet["beddengoed"]),
        "omzet_winkel": r0(omzet_winkel),
        "omzet_online": r0(omzet_online),
        **{k: np.round(gerapporteerd[k], 2) for k in
           ["tv", "radio", "online_video", "meta", "tiktok", "search_brand", "search_generic",
            "shopping_pmax", "display", "affiliate", "folders", "pr_influencers", "kameo_media"]},
        "tv_grp": np.round(tv_grp, 1),
        "radio_grp": np.round(radio_grp, 1),
        "online_video_impressies": r0(ov_impr),
        "meta_impressies": r0(meta_impr),
        "tiktok_impressies": r0(tiktok_impr),
        "search_brand_klikken": r0(brand_klikken),
        "search_generic_klikken": r0(generic_klikken),
        "shopping_klikken": r0(shopping_klikken),
        "display_impressies": r0(display_impr),
        "folders_oplage": r0(folders_oplage),
        "email_sends": email.astype(int),
        "korting_basis_pct": korting_basis.astype(int),
        "extra_actie": extra_actie,
        "extra_korting_pct": extra_korting.astype(int),
        "black_friday_week": black_friday_week,
        "winkels_nl": winkels,
        "consumentenvertrouwen_grote_aankopen": cv.astype(int),
        "prijsindex_woninginrichting": np.round(cpi, 2),
        "temperatuur_gem": np.round(temp, 1),
        "feestdag_week": feestdag_week,
        "schoolvakantie_aandeel": np.round(vakantie, 3),
        "salarisweek": salarisweek,
        "kameo_live": kameo_live,
        "concurrent_mediadruk": np.round(concurrent, 1),
        "merkzoekopdrachten": r0(merkzoek),
        "website_sessies": r0(website),
        "afspraken": r0(afspraken),
        "winkelbezoek": r0(winkelbezoek),
        "affiliate_omzet": r0(affiliate_omzet),
        **{k: r0(v) for k, v in platform.items()},
    })
    df.to_csv(OUT_CSV, index=False)

    schrijf_waarheid(weeks, spend, gerapporteerd, bijdrage, techniek, basis_route, media_route,
                     omzet_totaal, omzet_winkel, omzet_online, tv_golven, platform,
                     proef_uitkomst, n_test, exp, online_kanalen, afspraken_extra, afspraken_basis)
    print(f"Geschreven: {OUT_CSV.relative_to(ROOT)} ({len(df)} weken, {df.shape[1]} kolommen)")
    print(f"Geschreven: {OUT_TRUTH.relative_to(ROOT)}")
    print(f"Geschreven: {OUT_EXP.relative_to(ROOT)}")


# ============================================================================================
def eur(x: float) -> str:
    return f"€ {x / 1e6:,.2f} mln".replace(",", "X").replace(".", ",").replace("X", ".")


def nl(x: float, d: int = 2) -> str:
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def schrijf_waarheid(weeks, spend, gerapporteerd, bijdrage, techniek, basis_route, media_route,
                     omzet_totaal, omzet_winkel, omzet_online, tv_golven, platform,
                     proef_uitkomst, n_test, exp, online_kanalen, afspraken_extra,
                     afspraken_basis) -> None:
    n_jaar = len(weeks) / WEEKS_PER_YEAR
    totaal_omzet = omzet_totaal.sum()
    totaal_media = media_route["winkel"].sum() + media_route["online"].sum()
    basis_totaal = basis_route["winkel"].sum() + basis_route["online"].sum()
    verwacht_totaal = basis_totaal + totaal_media
    verwacht = {r: basis_route[r].sum() + media_route[r].sum() for r in ("winkel", "online")}
    corr_tv_radio = np.corrcoef(spend["tv"], spend["radio"])[0, 1]
    corr_tv_brand = np.corrcoef(spend["tv"], spend["search_brand"])[0, 1]
    kanalen = list(KANALEN) + ["email_sends"]

    def b(kanaal, route=None):
        if route is None:
            return bijdrage[(kanaal, "winkel")].sum() + bijdrage[(kanaal, "online")].sum()
        return bijdrage[(kanaal, route)].sum()

    regels = []
    w = regels.append
    w("# Waarheid bij de synthetische Swiss Sense-dataset")
    w("")
    w("> **Dit is een synthetische oefendataset.** Er staan geen echte cijfers van Swiss Sense in. "
      "Patronen (kanalen, campagnegolven, acties, winkels) zijn losjes gebaseerd op openbare informatie "
      "(zie `docs/swiss-sense/`). Omzet, budgetten en effecten zijn bedacht.")
    w(">")
    w("> **Blinde toets:** zet de waarden uit dit bestand níet in de priors van het model. "
      "Gebruik ze alleen om achteraf te controleren of het model ze terugvindt. "
      "De proef in `swiss_sense_experimenten.csv` mag wél in het model: dat is een meting die Swiss Sense "
      "in het echt ook zou hebben.")
    w("")
    w(f"Gemaakt met `scripts/genereer_swiss_sense.py`, startgetal toeval {SEED}. "
      "Opnieuw draaien geeft precies dezelfde dataset.")
    w("")
    w("## 1. Omvang")
    w("")
    w("| Wat | Waarde |")
    w("|---|---|")
    w(f"| Periode | {weeks[0].date()} t/m de week van {weeks[-1].date()} ({len(weeks)} weken) |")
    w(f"| Omzet per jaar (gemiddeld) | {eur(totaal_omzet / n_jaar)} |")
    w(f"| waarvan winkel | {eur(omzet_winkel.sum() / n_jaar)} ({nl(100 * omzet_winkel.sum() / totaal_omzet, 1)}%) |")
    w(f"| waarvan online | {eur(omzet_online.sum() / n_jaar)} ({nl(100 * omzet_online.sum() / totaal_omzet, 1)}%) |")
    for jaar in sorted(set(weeks.year)):
        m = weeks.year == jaar
        w(f"| Omzet {jaar} ({m.sum()} weken) | {eur(omzet_totaal[m].sum())} |")
    w(f"| Mediabudget per jaar (werkelijk, incl. affiliate) | "
      f"{eur(sum(s.sum() for s in spend.values()) / n_jaar)} |")
    w(f"| Aandeel van de omzet dat door media komt (verwacht) | {nl(100 * totaal_media / verwacht_totaal, 1)}% |")
    w(f"| Aandeel van de winkelomzet dat door media komt | "
      f"{nl(100 * media_route['winkel'].sum() / verwacht['winkel'], 1)}% |")
    w(f"| Aandeel van de online omzet dat door media komt | "
      f"{nl(100 * media_route['online'].sum() / verwacht['online'], 1)}% |")
    w("")
    w("## 2. Hoofdvraag: wat levert elk kanaal op in de winkel en online?")
    w("")
    w("ROAS = extra omzet (incl. naijleffect) per euro **werkelijke** besteding over de hele periode, "
      "zonder het toeval. *Winkel* = extra winkelomzet, *online* = extra online omzet. "
      "Online kanalen zijn alle kanalen behalve tv, radio en folders.")
    w("")
    w("| Kanaal | Soort | Besteding totaal | ROAS winkel | ROAS online | **ROAS totaal** | "
      "Deel in winkel | Halfwaarde online / winkel (wk) | Verzadiging |")
    w("|---|---|---|---|---|---|---|---|---|")
    for kanaal in kanalen:
        soort = "offline" if kanaal in OFFLINE_KANALEN else "online"
        deel, h_on, h_wi = ROUTE[kanaal]
        if kanaal == "email_sends":
            w(f"| `email_sends` | {soort} | geen kosten | – | – | – | {int(deel * 100)}% | "
              f"{h_on} / {h_wi} | geen |")
            continue
        sp = spend[kanaal].sum()
        verz = KANALEN[kanaal]["verzadiging"] or "geen (lineair)"
        w(f"| `{kanaal}` | {soort} | {eur(sp)} | {nl(b(kanaal, 'winkel') / sp)} | "
          f"{nl(b(kanaal, 'online') / sp)} | **{nl(b(kanaal) / sp)}** | {int(deel * 100)}% | "
          f"{h_on} / {h_wi} | {verz} |")
    w("")
    on_sp = sum(spend[k].sum() for k in online_kanalen if k != "email_sends")
    on_wi = sum(b(k, "winkel") for k in online_kanalen)
    on_on = sum(b(k, "online") for k in online_kanalen)
    w(f"**Samen leveren de online kanalen {eur(on_wi)} winkelomzet en {eur(on_on)} online omzet op** "
      f"(incl. email). Van elke euro die online kanalen opleveren, landt {nl(100 * on_wi / (on_wi + on_on), 0)}% "
      f"in de winkel. Per euro online besteding: ROAS winkel {nl(on_wi / on_sp)}, online {nl(on_on / on_sp)}.")
    w("")
    meta_rap = b("meta") / gerapporteerd["meta"].sum()
    w(f"**Meta en de meetbreuk:** op de gerapporteerde kolom `meta` (vanaf {META_MEETBREUK.date()} "
      f"10% te hoog) is de totale ROAS {nl(meta_rap)}. Op de werkelijke besteding is hij "
      f"{nl(b('meta') / spend['meta'].sum())}.")
    w("")
    w("### Klantreis: online → afspraak of binnenloop → winkel")
    w("")
    w(f"Van de winkelomzet die online kanalen opleveren, loopt {int(AANDEEL_VIA_AFSPRAAK * 100)}% via een "
      f"online gemaakte afspraak (gemiddeld € {nl(WAARDE_PER_AFSPRAAK, 0)} winkelomzet per afspraak) en "
      f"{int(100 - AANDEEL_VIA_AFSPRAAK * 100)}% via mensen die zonder afspraak binnenlopen. "
      f"Basisafspraken: {int(BASIS_VIA_AFSPRAAK * 100)}% van de basis-winkelomzet slapen, gedeeld door "
      f"€ {nl(WAARDE_PER_AFSPRAAK, 0)}. Opkomst bij een afspraak {int(OPKOMST_AFSPRAAK * 100)}%; "
      f"binnenlopers kopen in {int(CONVERSIE_BINNENLOPER * 100)}% van de bezoeken, gemiddelde bon "
      f"€ {nl(BON_WINKEL, 0)}.")
    w("")
    w(f"Gemiddeld per week: {nl(afspraken_basis.mean(), 0)} basisafspraken en "
      f"{nl(afspraken_extra.mean(), 0)} extra afspraken door online media.")
    w("")
    w("`afspraken`, `winkelbezoek` en `website_sessies` zijn tussenstappen: ze horen **niet** als verklarende "
      "factor in het model van de winkelomzet (dan meet je het effect van online weg). Ze zijn wel bruikbaar "
      "om achteraf te controleren of de route klopt.")
    w("")
    w("### Technische parameters per route")
    w("")
    w("Per kanaal en route: bijdrage(t) = beta × logistic(adstock(invoer)(t) / schaal, lam), met "
      "logistic(x, lam) = (1 − e^(−lam·x)) / (1 + e^(−lam·x)). Adstock is geometrisch en genormaliseerd "
      f"(de gewichten tellen op tot 1), l_max = {L_MAX}, alpha = 0,5^(1/halfwaardetijd). "
      "Schaal = het gemiddelde van de geadstockte invoer over de weken waarin die groter is dan 0. "
      "Bij tv is de invoer `tv_grp` (het bereik), niet de besteding. Affiliate is lineair. "
      "Beta is per route gekozen zodat ROAS × deel per route uitkomt.")
    w("")
    w("| Kanaal | Route | Invoer | alpha | lam | schaal | beta (€) |")
    w("|---|---|---|---|---|---|---|")
    for (kanaal, route), t in techniek.items():
        w(f"| `{kanaal}` | {route} | `{t['invoer']}` | {nl(t['alpha'], 3)} | "
          f"{'–' if t['lam'] is None else nl(t['lam'], 1)} | "
          f"{'–' if t['schaal_x'] is None else nl(t['schaal_x'], 1)} | "
          f"{'–' if t['beta'] is None else nl(t['beta'], 2 if t['beta'] < 10 else 0)} |")
    w("")
    w(f"Email: € {nl(EFFECT['email_per_100k_in_actieweek'], 0)} omzet per 100.000 verstuurde mails, "
      "alleen in weken met een extra actie, verdeeld over winkel en online volgens de tabel.")
    w("")
    w("## 2a. Wat de platforms zelf rapporteren")
    w("")
    w("De kolommen `*_platform_omzet` bootsen de conversiewaarde na die Meta Ads en Google Ads zelf tonen. "
      "Ze zien alleen online aankopen, en rekenen zich ook aankopen toe die zonder de advertentie toch "
      "waren gekomen (vooral merkzoeken). **Gebruik ze niet als invoer van het model**; ze dienen om te laten "
      "zien hoe ver de platformcijfers van het echte effect af liggen.")
    w("")
    w("| Kolom | Kanaal | Platform-ROAS | Werkelijke ROAS online | Werkelijke ROAS totaal |")
    w("|---|---|---|---|---|")
    for kolom, kanaal in (("meta_platform_omzet", "meta"),
                          ("google_search_brand_platform_omzet", "search_brand"),
                          ("google_search_generic_platform_omzet", "search_generic"),
                          ("google_shopping_platform_omzet", "shopping_pmax")):
        sp = gerapporteerd[kanaal][~np.isnan(gerapporteerd[kanaal])].sum()
        w(f"| `{kolom}` | `{kanaal}` | {nl(platform[kolom].sum() / sp)} | "
          f"{nl(b(kanaal, 'online') / spend[kanaal].sum())} | {nl(b(kanaal) / spend[kanaal].sum())} |")
    w("")
    w("Platform-ROAS is gerekend op de besteding zoals die in de dataset staat (bij Meta dus inclusief de meetbreuk).")
    w("")
    w("## 2b. De proef met Meta (geo-holdout)")
    w("")
    w(f"Van {PROEF_START.date()} tot en met de week van {PROEF_EINDE.date()} ({n_test} weken) stond Meta uit in "
      f"{int(PROEF_REGIO_AANDEEL * 100)}% van de regio's. De landelijke Meta-besteding was in die weken "
      f"{int(PROEF_REGIO_AANDEEL * 100)}% lager; dat zit al in de kolom `meta`. De omzet is gemeten over de "
      f"testweken plus {PROEF_NAWEKEN} naweken (voor het naijleffect).")
    w("")
    w("| Uitkomst | Werkelijk verschil (hele venster) | Per testweek | Gemeten per testweek (in csv) | Standaardfout |")
    w("|---|---|---|---|---|")
    for _, rij in exp.iterrows():
        route = {"omzet_winkel": "winkel", "omzet_online": "online", "omzet": "totaal"}[rij["uitkomstmaat"]]
        w(f"| `{rij['uitkomstmaat']}` | € {nl(proef_uitkomst[route], 0)} | € {nl(proef_uitkomst[route] / n_test, 0)} | "
          f"€ {nl(rij['gemeten_extra_omzet_per_testweek'], 0)} | € {nl(rij['standaardfout_per_testweek'], 0)} |")
    rij = exp.iloc[0]
    w("")
    w(f"Ingehouden Meta-besteding: gemiddeld € {nl(rij['extra_besteding_per_week_zonder_holdout'], 0)} per testweek "
      f"(in de eenheden van de kolom `meta`), bij een besteding van € {nl(rij['besteding_per_week_tijdens_test'], 0)} "
      "per week tijdens de test.")
    w("")
    w("De gemeten waarde heeft één meetfout (dezelfde voor alle drie de uitkomsten), net als bij een echte proef.")
    w("")
    w("## 3. Acties, winkels en externe factoren")
    w("")
    w("Deze werken vermenigvuldigend op de basisomzet (niet op de media-bijdrage), in de winkel en online gelijk.")
    w("")
    w("| Factor | Effect |")
    w("|---|---|")
    w(f"| `korting_basis_pct` | +{nl(100 * EFFECT['korting_basis_per_punt'], 1)}% per procentpunt boven 30 |")
    w(f"| `extra_korting_pct` | +{nl(100 * EFFECT['extra_korting_per_punt'], 1)}% per procentpunt |")
    w(f"| `black_friday_week` | +{nl(100 * EFFECT['black_friday_week'], 0)}% bovenop de korting |")
    w(f"| `winkels_nl` | +{nl(100 * EFFECT['winkel'], 1)}% per extra winkel, opbouw over 8 weken na opening |")
    w(f"| `consumentenvertrouwen_grote_aankopen` | +{nl(100 * EFFECT['consumentenvertrouwen'], 1)}% per punt t.o.v. het gemiddelde |")
    w(f"| `prijsindex_woninginrichting` | omzet ∝ (index / index week 1)^{nl(EFFECT['prijs_elasticiteit_omzet'], 1)} |")
    w(f"| `temperatuur_gem` | {nl(100 * EFFECT['temperatuur_boven_20'], 1)}% per graad boven 20 °C |")
    w(f"| `feestdag_week` | {nl(100 * EFFECT['feestdag_week'], 0)}% |")
    w(f"| `schoolvakantie_aandeel` | {nl(100 * EFFECT['schoolvakantie'], 0)}% × aandeel |")
    w(f"| `salarisweek` | +{nl(100 * EFFECT['salarisweek'], 0)}% |")
    w(f"| `concurrent_mediadruk` | {nl(100 * EFFECT['concurrent_per_punt_boven_100'], 2)}% per punt boven 100 |")
    w(f"| Trend | volgt het jaarniveau van Google Trends 'swiss sense' (elasticiteit {nl(TRENDS_NIVEAU_ELASTICITEIT, 1)}) |")
    w("| Seizoen | volgt Google Trends 'swiss sense' per maand (hoog januari, augustus en november; laag juni en december); acties en kalender zitten daar per maand al in |")
    w("")
    w("Winkelopeningen: " + "; ".join(f"{d.date()} {plaats}" for d, plaats in WINKELOPENINGEN) + ".")
    w("")
    w("## 4. Bewust ingebouwde problemen")
    w("")
    w("| Probleem | Waar |")
    w("|---|---|")
    w(f"| Tv en radio lopen samen | correlatie tussen de bestedingen {nl(corr_tv_radio)} |")
    w(f"| Merkzoeken komt door tv | `search_brand`-kosten volgen `merkzoekopdrachten`, die stijgen met tv "
      f"(correlatie tv en search_brand {nl(corr_tv_brand)}) |")
    w("| Affiliatekosten volgen de omzet | `affiliate` = 7% van `affiliate_omzet` (10% van de online omzet) |")
    w("| Reclame valt samen met acties | meta, display, folders, tiktok en search hoger in actieweken |")
    w(f"| Drukke jaarwisseling 2025-2026 | Kameo vanaf {KAMEO_START.date()}, winkelopeningen dec 2025 – jan 2026 |")
    w(f"| Onverklaarde piek | week van {PIEK_WEEK.date()}: omzet slapen × {nl(PIEK_FACTOR)} (geen oorzaak in de data) |")
    w(f"| Meetbreuk | `meta` vanaf {META_MEETBREUK.date()} 10% te hoog gerapporteerd (bereik ongewijzigd) |")
    w("| Ontbrekende weken | `folders` en `folders_oplage` leeg in de weken van "
      + ", ".join(str(d.date()) for d in FOLDERS_ONTBREKEND)
      + ". De folders liepen wél: het effect zit in de omzet. |")
    w("| Kleine kanalen | `tiktok` (vanaf " + str(TIKTOK_START.date()) + ") en `pr_influencers` |")
    w("| Tussenstappen | `merkzoekopdrachten`, `website_sessies`, `afspraken`, `winkelbezoek`, "
      "`affiliate_omzet`: níet als verklarende factor gebruiken |")
    w("| Platformcijfers | `*_platform_omzet` overschatten het online effect en missen de winkel |")
    w(f"| Proef in de data | `meta` {int(PROEF_REGIO_AANDEEL * 100)}% lager van {PROEF_START.date()} t/m "
      f"{PROEF_EINDE.date()} |")
    w("")
    w("Tv-golven (start, aantal weken): " + "; ".join(f"{s.date()} ({l})" for s, l in tv_golven) + ".")
    w("")
    w("## 5. Bronnen van de echte reeksen")
    w("")
    w("- CBS StatLine 83693NED, consumentenvertrouwen, 'gunstige tijd voor grote aankopen' (gecorrigeerd), "
      "per maand. December 2026 ontbrak en is gelijkgesteld aan november 2026. Licentie CC BY 4.0.")
    w("- CBS StatLine 86141NED, CPI 2025=100, categorie 051110 'Meubelen voor het huis', per maand. "
      "December 2026 idem. Licentie CC BY 4.0.")
    w("- KNMI daggegevens, station 260 De Bilt, etmaalgemiddelde temperatuur, weekgemiddelde. "
      "Licentie CC BY 4.0.")
    w("- De data van de zomervakanties per regio zijn een benadering en niet nagekeken.")
    w("")
    OUT_TRUTH.write_text("\n".join(regels) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
