"""Bouw de weekdataset voor het MMM van Van den Udenhout (fictieve proefdata).

Invoer : data/udenhout/raw/ (3 bestanden, ongewijzigd)
Uitvoer: data/udenhout/model/udenhout_weekly.csv
         data/udenhout/model/wijzigingslog.md   (elke ingreep, met aantallen)
         data/udenhout/model/aansluiting_facturen.csv (media vs. facturen per maand)

Besluiten (zie mmm-workspace/discovery/answers.md):
- target = alle CRM-leads, alle bronnen, zonder testvestiging; lege week jun-2025 = ontbrekend:
  gevuld met gemiddelde buurweken + indicator ontbrekende_leadweek (fase 4), zodat die week
  de schattingen per kanaal niet beinvloedt
- facturen leidend voor mediakosten
- AutoScout24 + Marktplaats samen; Google Search merk + generiek samen (fase 4: r=0,98)
- website_bezoeken weggelaten (mediator)
- weken: ISO-week, start maandag

Draaien:
    .venv-mmm/bin/python scripts/prepare_udenhout.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "udenhout" / "raw"
OUT = ROOT / "data" / "udenhout" / "model"
ONLINE = RAW / "1_online_media_export_2023-2025.csv"
XLSX = RAW / "2_udenhout_leads_offline_media_facturen.xlsx"
OVERIG = RAW / "3_overige_variabelen_per_week.csv"

FIRST_WEEK = pd.Timestamp("2023-01-02")  # maandag ISO-week 2023-W01
LAST_WEEK = pd.Timestamp("2025-12-22")   # maandag ISO-week 2025-W52
MISSING_LEAD_WEEKS = [pd.Timestamp("2025-06-02")]

log: list[str] = []


def note(msg: str) -> None:
    log.append(f"- {msg}")
    print(msg)


def nl_number(s: pd.Series) -> pd.Series:
    """'1.234,56' -> 1234.56. Faalt hard bij iets wat geen getal is (geen errors='coerce')."""
    return pd.to_numeric(s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))


def week_monday(dt: pd.Series) -> pd.Series:
    return dt - pd.to_timedelta(dt.dt.day_of_week, unit="D")


def online_channel(platform: str, campagne: str) -> str:
    c = campagne.lower()
    if platform == "Google Ads":
        if "youtube" in c:
            return "youtube"
        return "google_search"  # merk + generiek samen: wekelijks r=0,98, niet te scheiden
    return {
        "Facebook Ads": "meta",
        "Meta Ads": "meta",
        "DV360": "display",
        "AutoScout24": "occasionplatforms",
        "Marktplaats": "occasionplatforms",
    }[platform]


INVOICE_POST = {
    "AutoScout24": "AutoScout24 + Marktplaats",
    "Marktplaats": "AutoScout24 + Marktplaats",
    "DV360": "DV360 / Display",
    "Google Ads": "Google Ads (Search + YouTube)",
    "Facebook Ads": "Meta (Facebook/Instagram)",
    "Meta Ads": "Meta (Facebook/Instagram)",
}
# Drie plekken waar export/planning niet aansluit op de factuur (fase 1). Factuur is leidend;
# de oorzaak is per geval gevonden en hieronder gericht hersteld, met controle op het factuurbedrag.
GOOGLE_TYPO = ("12-02-2025", "udh-search-occasions-generiek")          # 41.133,00 i.p.v. 411,33
META_MISSING_DAYS = pd.date_range("2024-08-05", "2024-08-18")           # 2 weken ontbreken in de export
RADIO_THOUSANDS = ["2024-W43", "2024-W44"]                               # 6,50 en 5,10 = duizenden euro


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    facturen = pd.read_excel(XLSX, sheet_name="Facturen")
    inv = facturen.set_index(["Factuurpost", "Maand"])["Bedrag excl. btw"]

    # ---------------- Online media ----------------
    on = pd.read_csv(ONLINE, sep=";", encoding="utf-8-sig", dtype=str)
    on["kosten"] = nl_number(on["Kosten"])
    on["dt"] = pd.to_datetime(on["Datum"], format="%d-%m-%Y")
    n0 = len(on)
    on = on.drop_duplicates(["Datum", "Platform", "Campagne", "Kosten", "Impressies", "Klikken"])
    note(f"Online: {n0 - len(on)} exact dubbele regels verwijderd (maart 2024).")
    test = on["Campagne"].eq("Test_Campagne_Intern")
    note(f"Online: testcampagne verwijderd ({test.sum()} regels, € {on.loc[test, 'kosten'].sum():,.2f}).")
    on = on[~test].copy()
    on["kanaal"] = [online_channel(p, c) for p, c in zip(on["Platform"], on["Campagne"])]
    on["post"] = on["Platform"].map(INVOICE_POST)
    on["maand"] = on["dt"].dt.strftime("%Y-%m")
    note("Online: Google-campagnenamen 2025 (udh-...) en 2023-24 (UDH_...) samengevoegd; "
         "'Facebook Ads' (t/m jun 2024) en 'Meta Ads' (vanaf jul 2024) samen als meta.")
    note("Online: creditnota AutoScout24 (€ -412,50, 4-11-2024) behouden; staat ook op de factuur.")

    # Google feb 2025: komma-fout in één regel.
    m = on["Datum"].eq(GOOGLE_TYPO[0]) & on["Campagne"].eq(GOOGLE_TYPO[1])
    assert m.sum() == 1
    old = on.loc[m, "kosten"].iloc[0]
    on.loc[m, "kosten"] = old / 100
    feb = on.loc[on["post"].eq("Google Ads (Search + YouTube)") & on["maand"].eq("2025-02"), "kosten"].sum()
    assert abs(feb - inv[("Google Ads (Search + YouTube)", "2025-02")]) < 1, feb
    note(f"Google {GOOGLE_TYPO[0]} {GOOGLE_TYPO[1]}: kosten € {old:,.2f} -> € {old / 100:,.2f} (komma-fout; "
         f"impressies/klikken normaal). Februari 2025 sluit daarna exact aan op de factuur (€ {feb:,.2f}).")

    # Meta aug 2024: 14 dagen ontbreken; verschil met de factuur gelijk over die dagen verdeeld.
    post = "Meta (Facebook/Instagram)"
    have = on.loc[on["post"].eq(post) & on["maand"].eq("2024-08"), "kosten"].sum()
    assert not on.loc[on["post"].eq(post), "dt"].isin(META_MISSING_DAYS).any()
    gap = inv[(post, "2024-08")] - have
    fill = pd.DataFrame({"dt": META_MISSING_DAYS, "kosten": gap / len(META_MISSING_DAYS),
                         "kanaal": "meta", "post": post, "maand": "2024-08"})
    on = pd.concat([on, fill], ignore_index=True)
    note(f"Meta 5 t/m 18 aug 2024: geen regels in de export (2 weken). Verschil met de factuur "
         f"(€ {gap:,.2f}) gelijk verdeeld over die 14 dagen (€ {gap / 14:,.2f} per dag). "
         "Aanname: de verdeling binnen de campagnes is onbekend; alleen het kanaaltotaal telt.")

    on["week"] = week_monday(on["dt"])
    media = on.pivot_table(index="week", columns="kanaal", values="kosten", aggfunc="sum")

    # ---------------- Offline media ----------------
    off = pd.read_excel(XLSX, sheet_name="Offline media")
    off["week"] = [pd.Timestamp.fromisocalendar(int(w[:4]), int(w[6:]), 1) for w in off["Week"]]
    off = off.rename(columns={"Radio (EUR)": "radio", "Buitenreclame (EUR)": "buitenreclame"})
    off[["radio", "buitenreclame"]] = off[["radio", "buitenreclame"]].fillna(0.0)
    note("Offline: lege cellen = geen campagne -> 0.")
    # Maandtoewijzing van een ISO-week: de maand van de maandag (zelfde regel als bij de aansluiting).
    off["maand"] = off["week"].dt.strftime("%Y-%m")
    m = off["Week"].isin(RADIO_THOUSANDS)
    old = off.loc[m, "radio"].tolist()
    assert all(v < 100 for v in old), old
    off.loc[m, "radio"] *= 1000
    note(f"Radio {', '.join(RADIO_THOUSANDS)}: planning {old} -> {off.loc[m, 'radio'].tolist()} "
         "(bedragen in duizenden ingevuld). Okt+nov 2024 sluiten daarna aan op de factuur "
         "(factuur verdeelt weken naar rato van de dagen per maand).")
    media = media.join(off.set_index("week")[["radio", "buitenreclame"]], how="outer")

    # ---------------- Leads (target) ----------------
    leads = pd.read_excel(XLSX, sheet_name="Leads")
    t = leads["Vestiging"].str.startswith("TEST")
    note(f"Leads: testvestiging verwijderd ({t.sum()} regels, {leads.loc[t, 'Aantal'].sum()} leads).")
    leads = leads[~t]
    leads["week"] = week_monday(leads["Datum"])
    y = leads.groupby("week")["Aantal"].sum().rename("leads").astype(float)

    # ---------------- Overige variabelen ----------------
    ov = pd.read_csv(OVERIG, dtype=str)
    ov["week"] = pd.to_datetime(ov["week_start"]) + pd.Timedelta(days=1)
    note("Overig: week_start (zondag) verschoven naar de maandag erna, zodat alle bronnen dezelfde weekindeling hebben.")
    ov["leaseprijs_index"] = pd.to_numeric(ov["leaseprijs_index"])
    small = ov["leaseprijs_index"] < 10
    ov.loc[small, "leaseprijs_index"] *= 100
    note(f"Overig: leaseprijs_index × 100 in {small.sum()} weken (2025 stond op schaal ~1,11 i.p.v. ~111).")
    onb = ov["concurrent_bestedingen_schatting"].eq("onbekend")
    ov["concurrent_bestedingen"] = pd.to_numeric(ov["concurrent_bestedingen_schatting"].mask(onb))
    ov["voorraad_occasions"] = pd.to_numeric(ov["voorraad_occasions"])
    nvr = ov["voorraad_occasions"].isna().sum()
    ov = ov.set_index("week").sort_index()
    ov["concurrent_bestedingen"] = ov["concurrent_bestedingen"].interpolate(limit_area="inside")
    ov["voorraad_occasions"] = ov["voorraad_occasions"].interpolate(limit_area="inside")
    note(f"Overig: concurrent_bestedingen 'onbekend' in {onb.sum()} weken -> lineair tussen buurweken.")
    note(f"Overig: voorraad_occasions leeg in {nvr} weken -> lineair tussen buurweken.")
    ov["showroom_actie"] = ov["showroom_actie"].notna().astype(int)
    note(f"Overig: showroom_actie als aan/uit (1 in {ov['showroom_actie'].sum()} weken); labels genegeerd.")
    ov["nieuwsbrief_verzonden"] = pd.to_numeric(ov["nieuwsbrief_verzonden"])
    note("Overig: website_bezoeken weggelaten (mediator).")
    ov = ov[["nieuwsbrief_verzonden", "leaseprijs_index", "concurrent_bestedingen",
             "voorraad_occasions", "showroom_actie"]]

    # ---------------- Samenvoegen ----------------
    weeks = pd.date_range(FIRST_WEEK, LAST_WEEK, freq="W-MON")
    df = pd.DataFrame(index=weeks).join(y).join(media).join(ov)
    df.index.name = "week_start"
    channels = ["google_search", "meta", "occasionplatforms",
                "radio", "display", "buitenreclame", "youtube"]
    df[channels] = df[channels].fillna(0.0)
    df["ontbrekende_leadweek"] = 0
    for w in MISSING_LEAD_WEEKS:
        prev, nxt = df.loc[w - pd.Timedelta(weeks=1), "leads"], df.loc[w + pd.Timedelta(weeks=1), "leads"]
        fill = round((prev + nxt) / 2)
        note(f"Leads: week {w.date()} ontbreekt in de CRM-export (exportfout). Gevuld met het gemiddelde van de "
             f"buurweken ({prev:.0f} en {nxt:.0f} -> {fill}) plus indicator ontbrekende_leadweek = 1; "
             "die indicator vangt het verschil op, zodat deze week de schattingen per kanaal niet beinvloedt.")
        df.loc[w, "leads"] = fill
        df.loc[w, "ontbrekende_leadweek"] = 1
    # Fase 6: lineaire trend (0 in de eerste week, 1 in de laatste) en kerstperiode.
    df["trend"] = [i / (len(df) - 1) for i in range(len(df))]
    md = df.index.month * 100 + df.index.day
    df["kerstperiode"] = ((md >= 1215) & (md <= 1228)).astype(int)
    note(f"Fase 6: trend toegevoegd (rechte lijn 0 -> 1) en kerstperiode "
         f"(weken die beginnen tussen 15 en 28 december: {int(df['kerstperiode'].sum())} weken).")
    # Fase 7: pymc-marketing schaalt stuurvariabelen niet (de prior voor hun effect is bedoeld voor
    # waarden rond 0-1). Continue variabelen: gecentreerd en gedeeld door hun bereik (-0,5..0,5),
    # zodat het effect = verschil in leads tussen laagste en hoogste week. Ruwe kolommen blijven staan.
    for col in ["leaseprijs_index", "concurrent_bestedingen", "voorraad_occasions"]:
        v = df[col]
        df[f"{col}_geschaald"] = (v - v.mean()) / (v.max() - v.min())
    note("Fase 7: leaseprijs_index, concurrent_bestedingen en voorraad_occasions ook geschaald opgenomen "
         "(kolommen *_geschaald: gecentreerd, gedeeld door bereik), omdat pymc-marketing stuurvariabelen "
         "niet zelf schaalt.")
    dropped = sorted(set(media.index) - set(weeks))
    if dropped:
        note(f"Venster: {len(dropped)} mediaweek(en) buiten {FIRST_WEEK.date()} t/m {LAST_WEEK.date()} "
             f"niet gebruikt: {[d.date().isoformat() for d in dropped]}.")
    df = df[["leads", *channels, "nieuwsbrief_verzonden", "leaseprijs_index",
             "concurrent_bestedingen", "voorraad_occasions", "showroom_actie", "ontbrekende_leadweek", "trend", "kerstperiode",
             "leaseprijs_index_geschaald", "concurrent_bestedingen_geschaald",
             "voorraad_occasions_geschaald"]].round(4)

    gaps = df.isna().sum()
    if gaps.any():
        print("FOUT: lege waarden buiten leads:\n", gaps[gaps > 0])
        return 1

    # ---------------- Aansluiting op facturen (per jaar) ----------------
    year_media = df[channels].groupby(df.index.year).sum()
    rows = []
    groups = {
        "Google Ads (Search + YouTube)": ["google_search", "youtube"],
        "Meta (Facebook/Instagram)": ["meta"],
        "AutoScout24 + Marktplaats": ["occasionplatforms"],
        "DV360 / Display": ["display"],
        "Radio (mediabureau)": ["radio"],
        "Buitenreclame (mediabureau)": ["buitenreclame"],
    }
    facturen["jaar"] = facturen["Maand"].str[:4].astype(int)
    fy = facturen.groupby(["Factuurpost", "jaar"])["Bedrag excl. btw"].sum()
    for post, cols in groups.items():
        for jaar in (2023, 2024, 2025):
            model = year_media.loc[jaar, cols].sum()
            f = fy[(post, jaar)]
            rows.append({"post": post, "jaar": jaar, "dataset": round(model, 2), "factuur": round(f, 2),
                         "verschil": round(model - f, 2) + 0.0, "verschil_pct": round(100 * (model - f) / f, 2) + 0.0})
    rec = pd.DataFrame(rows)
    rec.to_csv(OUT / "aansluiting_facturen.csv", index=False)
    total = rec["dataset"].sum() / rec["factuur"].sum() - 1
    note(f"Aansluiting: totaal dataset vs. facturen 2023-2025: {100 * total:+.2f}% "
         f"(grootste afwijking per post/jaar: {rec['verschil_pct'].abs().max():.2f}%). "
         "Resterende verschillen komen door weken die over een jaargrens lopen.")

    df.to_csv(OUT / "udenhout_weekly.csv", date_format="%Y-%m-%d")
    (OUT / "wijzigingslog.md").write_text(
        "# Wijzigingslog weekdataset Van den Udenhout\n\n"
        "Gemaakt door `scripts/prepare_udenhout.py` uit `data/udenhout/raw/`. "
        f"Resultaat: {len(df)} weken × {df.shape[1]} kolommen.\n\n" + "\n".join(log) + "\n",
        encoding="utf-8",
    )
    print(f"\nKlaar: {len(df)} weken -> {OUT / 'udenhout_weekly.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
