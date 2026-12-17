"""Bouw het MMM-rapport voor Swiss Sense (fictief voorbeeld op synthetische data).

Leest docs/swiss-sense/rapport/analyse.json (en blinde_toets.json) en de figuren, en schrijft
  docs/swiss-sense/rapport/rapport.html   scherm- en printversie
  docs/swiss-sense/rapport/rapport.pdf    A4, omslag zonder voettekst, daarna op elke pagina
                                          de vermelding "synthetische oefendata" en een paginanummer

De inhoudsopgave krijgt paginanummers in twee rondes: eerst een proefdruk, daarna worden de
pagina's van de hoofdstukken opgezocht (onzichtbare markeringen) en ingevuld.

Gebruik: .venv-mmm/bin/python scripts/rapport_swiss_sense.py
(pypdf staat niet in de vaste omgeving; zet het pad met pypdf in PYTHONPATH. De PDF wordt gedrukt met
node scripts/druk_pdf.js, dat Playwright met Chromium gebruikt.)
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "docs" / "swiss-sense" / "rapport"
A = json.loads((MAP / "analyse.json").read_text())
B = json.loads((MAP / "blinde_toets.json").read_text()) if (MAP / "blinde_toets.json").exists() else None
DATUM = "december 2026"
DISCLAIMER = "Fictief voorbeeld op synthetische oefendata: geen echte cijfers van Swiss Sense"

# ------------------------------------------------------------------------------------------
# opmaak van getallen (Nederlands)
# ------------------------------------------------------------------------------------------


def _nl(x: float, d: int) -> str:
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def dec(x: float, d: int = 2) -> str:
    return _nl(x, d)


def mln(x: float, d: int = 1) -> str:
    return f"€ {_nl(x / 1e6, d)} mln"


def mlnk(x: float, d: int = 1) -> str:      # zonder euroteken en 'mln', voor intervallen
    return _nl(x / 1e6, d)


def eur(x: float) -> str:
    return f"€ {_nl(x, 0)}"


def pct(x: float, d: int = 0) -> str:
    return f"{_nl(100 * x, d)}%"


def iv(q: dict, f=dec, **kw) -> str:
    return f"{f(q['p05'], **kw)} – {f(q['p95'], **kw)}"


def med_iv(q: dict, f=dec, **kw) -> str:
    return f"{f(q['med'], **kw)} <span class='iv-in'>({iv(q, f, **kw)})</span>"


def breedte(q: dict) -> str:
    """Interval in woorden: hoe zeker is het?"""
    if q["p05"] <= 0:
        return "zeer breed"
    r = q["p95"] / q["p05"]
    return "vrij smal" if r < 2 else ("breed" if r < 4 else "zeer breed")


def L(c: str) -> str:
    return A["labels"].get(c, c)


esc = html.escape

# ------------------------------------------------------------------------------------------
# kerngetallen
# ------------------------------------------------------------------------------------------
K = A["kanaal"]
KAN = A["kanalen"]
BETAALD = [c for c in KAN if c != "email_sends"]
ONLINE = [c for c in BETAALD if c not in A["offline"]]
OFFL = [c for c in BETAALD if c in A["offline"]]
G_ON, G_OFF = A["groepen"]["online"], A["groepen"]["offline"]
OMZ = A["omzet"]
DW, DO = A["diagnostiek"]["winkel"], A["diagnostiek"]["online"]
FW, FO = A["fit"]["winkel"], A["fit"]["online"]
BUD = A["budget"]
SCEN = {(s["budgetfactor"], s["vangrail"]): s for s in BUD["scenarios"]}


def kies_advies() -> dict:
    """Het grootste veilige stapje bij gelijk budget: >= 90% kans op verbetering."""
    kandidaten = [SCEN[(1.0, v)] for v in (0.1, 0.25) if (1.0, v) in SCEN]
    goed = [s for s in kandidaten if s["kans_beter"] >= 0.9]
    return (goed[-1] if goed else kandidaten[0])


ADV = kies_advies()
ROAS_SORT = sorted(BETAALD, key=lambda c: -K[c]["roas_totaal"]["med"])
ON_SORT_WINKEL = sorted(ONLINE, key=lambda c: -K[c]["bijdrage_winkel_per_jaar"]["med"])

# ------------------------------------------------------------------------------------------
# bouwstenen
# ------------------------------------------------------------------------------------------
HOOFDSTUKKEN: list[dict] = []


def hoofdstuk(hid: str, nr: str, titel: str, inhoud: str, voor: str = "", subs: list | None = None) -> None:
    HOOFDSTUKKEN.append({"id": hid, "nr": nr, "titel": titel, "inhoud": inhoud, "voor": voor,
                         "subs": subs if subs is not None else re.findall(r'<h2 id="([^"]+)">(.*?)<span class="mk"', inhoud)})


def h2(hid: str, titel: str) -> str:
    return f'<h2 id="{hid}">{titel}<span class="mk">@@{hid}@@</span></h2>'


def fig(naam: str, kop: str, uitleg: str, breed: str = "100%") -> str:
    return (f'<figure><img src="figuren/{naam}.png" style="width:{breed}" alt="{esc(kop)}">'
            f'<figcaption><b>{kop}</b> {uitleg}</figcaption></figure>')


def tegel(getal: str, wat: str, ivtekst: str = "", rood: bool = False) -> str:
    return (f'<div class="tegel"><div class="getal{" rood" if rood else ""}">{getal}</div>'
            f'<div class="wat">{wat}</div>' + (f'<div class="iv">{ivtekst}</div>' if ivtekst else "") + "</div>")


def tabel(kop: list[str], rijen: list[list[str]], rechts: set[int] | None = None, klasse: str = "") -> str:
    rechts = rechts or set()
    th = "".join(f'<th class="{"r" if i in rechts else ""}">{k}</th>' for i, k in enumerate(kop))
    body = ""
    for r in rijen:
        cls = ""
        if r and isinstance(r[0], str) and r[0].startswith("§"):
            cls, r = ' class="som"', [r[0][1:], *r[1:]]
        body += f"<tr{cls}>" + "".join(f'<td class="{"r" if i in rechts else ""}">{v}</td>'
                                       for i, v in enumerate(r)) + "</tr>"
    return f'<table class="{klasse}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


def voorwie(*w: str) -> str:
    namen = {"dir": "Directie", "mkt": "Marketing", "an": "Analisten"}
    return "".join(f'<span class="voorwie {k}">{namen[k]}</span>' for k in w)


def status(ok: bool, tekst_ok: str = "in orde", tekst_nee: str = "let op") -> str:
    return f'<span class="status {"ok" if ok else "let"}">{tekst_ok if ok else tekst_nee}</span>'


# ------------------------------------------------------------------------------------------
# omslag, colofon, inhoud
# ------------------------------------------------------------------------------------------
def omslag() -> str:
    t = G_ON["winkel"]
    return f"""
<section class="omslag">
  <div class="merk">Swiss Sense <span>·</span> Media Mix Model</div>
  <div class="balk"></div>
  <h1>Wat levert online reclame op in de winkel?</h1>
  <div class="sub">Media Mix Model 2023–2026: de bijdrage van elk mediakanaal aan de omzet in de winkel en online,
  en een voorstel voor de verdeling van het mediabudget in 2027.</div>
  <div class="vlak"></div>
  <div class="kpi">
    {tegel(mln(t['med']), 'extra winkelomzet per jaar door online reclame', f"90%-interval € {iv(t, mlnk)} mln", True)}
    {tegel(pct(G_ON['aandeel_winkel']['med']), 'van het effect van online reclame landt in de winkel',
           f"90%-interval {iv(G_ON['aandeel_winkel'], pct)}")}
    {tegel('€ ' + dec(G_ON['roas_totaal_excl_email']['med']), 'omzet per euro online reclame (winkel + online)',
           f"90%-interval € {iv(G_ON['roas_totaal_excl_email'])}")}
  </div>
  <div class="stempel"><b>Fictief voorbeeld.</b> Dit rapport is gemaakt op synthetische oefendata. Patronen
  (kanalen, campagnes, acties, winkels, seizoen) zijn gebaseerd op openbare informatie en de zoekinteresse in
  Google; omzet, budgetten en effecten zijn bedacht. Het zijn geen echte cijfers van Swiss Sense, en Swiss Sense
  is niet bij dit rapport betrokken.</div>
  <div class="meta"><div><b>Rapport voor directie, marketing en analisten</b>Versie 1.0 · {DATUM}</div>
  <div style="text-align:right"><b>Synthetische oefendata</b>Niet voor besluitvorming</div></div>
</section>"""


def colofon() -> str:
    return f"""
<section class="pagina vel">
  <div class="disclaimer-balk"><span class="r">■</span> <b>{DISCLAIMER}.</b> Dit rapport laat zien wat een Media
  Mix Model kan. Alle omzet- en budgetcijfers zijn verzonnen; ze zijn wel zo gekozen dat het geheel realistisch is.</div>
  <h1 class="h">Leeswijzer</h1>
  <p class="lead">Dit rapport is voor drie groepen lezers geschreven. Elk hoofdstuk begint met de conclusie in gewone
  taal; de technische onderbouwing volgt daarna en in de bijlagen.</p>
  {tabel(["Lezer", "Lees in elk geval", "Tijd"], [
      [voorwie("dir"), "Hoofdstuk 1 (samenvatting) en hoofdstuk 9 (advies)", "10 minuten"],
      [voorwie("mkt"), "Hoofdstuk 1, 7 (resultaten), 8 (interpretatie), 9 (advies) en de kanaalprofielen in hoofdstuk 11", "45 minuten"],
      [voorwie("an"), "Alles, met de bijlagen A tot en met G voor de techniek, de controles en de blinde toets", "2 uur"],
  ])}
  <h2>Zo lees je de getallen</h2>
  <p>Een Media Mix Model rekent niet met één uitkomst maar met duizenden mogelijke uitkomsten die allemaal bij de data
  passen. Daarom staat bij elk getal een <b>90%-interval</b>: we zijn 90% zeker dat de echte waarde daartussen ligt.
  Het getal zelf is de <b>middelste schatting</b> (de mediaan). Een smal interval betekent dat de data het kanaal goed
  kunnen meten; een breed interval betekent dat je er voorzichtig mee moet zijn.</p>
  <p><b>ROAS</b> (return on ad spend) is de extra omzet per euro mediabudget, inclusief het naijleffect in de weken na
  de campagne. Een ROAS van 2,00 betekent: elke euro reclame leverde € 2,00 extra omzet op. Dit is omzet, geen winst.
  Bij een brutomarge van ongeveer 50% verdient een kanaal zich terug vanaf een ROAS van ongeveer 2.</p>
  <p>Alle begrippen staan in gewone taal in bijlage G.</p>
  <h2>Over dit rapport</h2>
  {tabel(["", ""], [
      ["Opdrachtgever (fictief)", "Swiss Sense B.V., Nederland, directie en marketing"],
      ["Periode in het model", "19 december 2022 tot en met 13 december 2026 (208 weken)"],
      ["Methode", "Bayesiaans Media Mix Model (pymc-marketing 1.5), twee modellen: winkelomzet en online omzet"],
      ["Data", "Synthetische weekdata, afgestemd op openbare informatie en Google Trends (zie hoofdstuk 5)"],
      ["Status", "Fictief voorbeeld, versie 1.0, " + DATUM],
  ])}
</section>"""


def inhoud(paginas: dict) -> str:
    regels = []
    for h in HOOFDSTUKKEN:
        p = paginas.get(h["id"], "")
        regels.append(f'<li><span class="nr">{h["nr"]}</span><span class="t">{h["titel"]}</span>'
                      f'<span class="doel">{h["voor"]}</span><span class="p">{p}</span></li>')
        for sid, st in h["subs"]:
            regels.append(f'<li class="sub"><span class="t">{st}</span><span class="p">{paginas.get(sid, "")}</span></li>')
    return f"""
<section class="pagina vel">
  <h1 class="h">Inhoud</h1>
  <ul class="toc">{''.join(regels)}</ul>
</section>"""


# ------------------------------------------------------------------------------------------
# hoofdstukken
# ------------------------------------------------------------------------------------------
def overzicht_kanalen() -> str:
    """Twee overzichtstabellen: alle betaalde kanalen en alle kanalen zonder mediabudget."""
    def ivr(q, f=dec, **kw):
        return f"{f(q['med'], **kw)}<span class='iv-in blok'>{iv(q, f, **kw)}</span>"

    def advies(c):
        if c not in ADV["factor"]:
            return "–"
        f = ADV["factor"][c] - 1
        return "gelijk" if abs(f) < 0.005 else ("+" if f > 0 else "") + pct(f)

    P = A["platform"]
    volg = sorted(BETAALD, key=lambda c: -K[c]["roas_totaal"]["med"])
    rijen = []
    for c in volg:
        k = K[c]
        plat = dec(P[c]["platform_roas"]) if c in P and P[c].get("platform_roas") else "–"
        rijen.append([
            f"{L(c)}<span class='iv-in blok'>{'offline' if c in OFFL else 'online'}</span>",
            mlnk(k["besteding_per_jaar"], 2),
            ivr(k["bijdrage_totaal_per_jaar"], mlnk, d=2),
            pct(k["aandeel_winkel"]["med"]),
            f"<b>{dec(k['roas_totaal']['med'])}</b><span class='iv-in blok'>{iv(k['roas_totaal'])}</span>",
            dec(k["roas_winkel"]["med"]),
            ivr(k["mroas_totaal"]),
            plat,
            dec(k["halfwaarde_weken"]["med"], 1),
            breedte(k["roas_totaal"]),
            advies(c),
        ])
    for naam, g, rk in (("Online samen (excl. e-mail)", G_ON, "roas_totaal_excl_email"), ("Offline samen", G_OFF, "roas_totaal")):
        rijen.append([f"§{naam}", mlnk(g["besteding_per_jaar"], 2), ivr(g["totaal"], mlnk, d=2), pct(g["aandeel_winkel"]["med"]),
                      ivr(g[rk]), dec(g["roas_winkel_excl_email"]["med"]) if "roas_winkel_excl_email" in g else "–",
                      "–", "–", "–", breedte(g[rk]), "–"])
    kop = ["Kanaal", "Besteding per jaar (€ mln)", "Extra omzet per jaar (€ mln)", "Deel in winkel", "ROAS totaal",
           "ROAS winkel", "mROAS (volgende euro)", "Platform meldt", "Halfwaarde­tijd (wk)", "Zekerheid", "Advies"]
    t1 = tabel(kop, rijen, set(range(1, 9)), "overzicht")

    e = K["email_sends"]
    per1000 = {q: e["bijdrage_totaal_per_jaar"][q] / e["besteding_per_jaar"] * 1000 for q in ("med", "p05", "p95")}
    t2 = tabel(["Kanaal", "Volume per jaar", "Extra omzet per jaar (€ mln)", "Deel in winkel", "Omzet per 1.000 mails (€)",
                "Halfwaarde­tijd (wk)", "Zekerheid"],
               [[f"E-mail<span class='iv-in blok'>eigen kanaal, geen mediabudget</span>",
                 f"{_nl(e['besteding_per_jaar'] / 1e6, 1)} mln mails", ivr(e["bijdrage_totaal_per_jaar"], mlnk, d=2),
                 pct(e["aandeel_winkel"]["med"]), ivr(per1000, _nl, d=0), dec(e["halfwaarde_weken"]["med"], 1),
                 breedte(e["bijdrage_totaal_per_jaar"])]],
               {1, 2, 3, 4, 5}, "overzicht")
    bj = [r for r in A["omzet"]["besteding_per_jaar_kanaal"] if r["j"] >= 2023]
    t3 = tabel(["Kanaal", "Besteding per jaar (€ mln)", "Platform meldt (ROAS)", "Waarom niet als oorzaak in het model"],
               [[L(c), mlnk(sum(r[c] for r in bj) / len(bj), 2), dec(P[c]["platform_roas"]), waarom]
                for c, waarom in (("search_brand", "Wie op 'Swiss Sense' zoekt, wil al kopen. De besteding volgt de vraag "
                                   "en wordt vooral door tv en andere reclame aangejaagd."),
                                  ("affiliate", "Kosten zijn een percentage van de verkoop: ze stijgen mee met de omzet, "
                                   "niet andersom."))],
               {1, 2}, "overzicht")
    return f"""
<div class="nieuwe-pagina"></div>
{h2("h1-overzicht", "Alle kanalen in één overzicht")}
<p>De belangrijkste cijfers per kanaal op één plek, van hoogste naar laagste ROAS. Het kleine grijze getal onder een
waarde is het 90%-interval: we zijn 90% zeker dat de echte waarde daartussen ligt. Uitleg per kanaal staat in
hoofdstuk 11, de begrippen in bijlage G.</p>
<h3>Betaalde kanalen</h3>
{t1}
<p class="klein"><b>Extra omzet</b> = omzet die er zonder het kanaal niet was geweest (winkel + online). <b>Deel in
winkel</b> = welk deel daarvan in de winkel wordt verkocht. <b>ROAS</b> = omzet per uitgegeven euro. <b>mROAS</b> = wat
de vólgende euro oplevert bij het huidige budget; boven 1 levert extra budget meer omzet op dan het kost (omzet, geen
marge). <b>Platform meldt</b> = de ROAS die Google of Meta zelf rapporteert (alleen online verkopen die het platform
ziet). <b>Halfwaardetijd</b> = na hoeveel weken de helft van het effect binnen is. <b>Zekerheid</b> = hoe breed het
90%-interval van de ROAS is: vrij smal (bovengrens minder dan 2× de ondergrens), breed (2–4×) of zeer breed (meer dan 4×).
<b>Advies</b> = aanbevolen eerste stap bij hetzelfde totaalbudget (hoofdstuk 9). De groepsregels zijn berekend over de
kanalen samen, niet opgeteld.</p>
<h3>Kanalen zonder mediabudget</h3>
{t2}
<p class="klein">E-mail kost geen mediabudget, dus een ROAS bestaat niet. In plaats daarvan staat er wat 1.000
verzonden mails opleveren. De zekerheid is hier beoordeeld op de extra omzet.</p>
<h3>Betaald, maar bewust niet als oorzaak in het model</h3>
{t3}
<p class="klein">Voor deze twee kanalen geeft het model geen ROAS. Hun hoge platformcijfers zijn vooral omzet die er
toch was gekomen. Zie hoofdstuk 6 voor de onderbouwing.</p>
"""


def h_samenvatting() -> None:
    t, a, r = G_ON["winkel"], G_ON["aandeel_winkel"], G_ON["roas_totaal_excl_email"]
    rw, ro = G_ON["roas_winkel_excl_email"], G_ON["roas_online_excl_email"]
    meta = A["platform"]["meta"]
    top_on = ON_SORT_WINKEL[:3]
    adv = ADV
    vg = pct(adv["vangrail"])
    up = SCEN[(1.1, adv["vangrail"])]
    plus = [c for c, f in adv["factor"].items() if f > 1.02]
    min_ = [c for c, f in adv["factor"].items() if f < 0.98]
    inhoud_ = f"""
<p class="lead">Online reclame verkoopt bedden in de winkel. Van alles wat de online kanalen opleveren, landt
ongeveer {pct(a['med'])} in de winkel. Dat deel zien Google en Meta in hun eigen rapportages niet, waardoor online
reclame daar veel minder lijkt op te leveren dan ze werkelijk doet.</p>
<div class="tegels">
  {tegel(mln(t['med']), 'extra winkelomzet per jaar door online reclame', f"90%-interval € {iv(t, mlnk)} mln", True)}
  {tegel(pct(a['med']), 'van het effect van online reclame landt in de winkel', f"90%-interval {iv(a, pct)}")}
  {tegel('€ ' + dec(r['med']), 'omzet per euro online reclame (winkel + online)', f"90%-interval € {iv(r)}")}
</div>
<h2>Wat we hebben onderzocht</h2>
<p>Swiss Sense verkoopt de meeste bedden in de winkel, maar steeds meer klanten oriënteren zich eerst online. Het
budget voor online reclame groeit. De vraag van de directie: <b>levert online reclame ook winkelomzet op, en welke
online activiteiten dragen daar het meest aan bij?</b> We hebben vier jaar weekcijfers geanalyseerd met een Media Mix
Model: een rekenmodel dat de omzet van elke week opsplitst in wat er toch was geweest (de basis) en wat elk
mediakanaal heeft toegevoegd. Dat hebben we twee keer gedaan: voor de winkelomzet en voor de online omzet.</p>
<h2>Wat we vonden</h2>
<div class="kernboodschap">1. Online reclame levert in de winkel meer op dan online: per euro {'€ ' + dec(rw['med'])} winkelomzet
(90%-interval € {iv(rw)}) tegenover {'€ ' + dec(ro['med'])} online omzet (€ {iv(ro)}).</div>
<p>Wie alleen naar de online verkoop kijkt, ziet dus maar ongeveer {pct(ro['med'] / r['med'])} van wat online reclame
oplevert.
Samen levert elke euro online reclame {'€ ' + dec(r['med'])} omzet op. Het interval is {breedte(r)}, maar ook de
voorzichtige ondergrens (€ {dec(r['p05'])}) ligt ruim boven de € 1.</p>
<div class="kernboodschap">2. De platformcijfers onderschatten online reclame. Meta rapporteert € {dec(meta['platform_roas'])}
per euro; het model komt, winkel meegeteld, op € {dec(meta['mmm_roas_totaal']['med'])} (90%-interval € {iv(meta['mmm_roas_totaal'])}).</div>
<p>Het verschil is de winkelomzet: mensen zien een advertentie, kijken online, en kopen hun bed in de winkel. Meta is het
best gemeten kanaal, omdat een eerdere proef met Meta in het model is meegenomen.</p>
<div class="kernboodschap">3. De online kanalen die de meeste winkelomzet opleveren zijn {L(top_on[0])}, {L(top_on[1])} en
{L(top_on[2])}.</div>
<p>Tv blijft het grootste afzonderlijke kanaal (ROAS {dec(K['tv']['roas_totaal']['med'])}, 90%-interval
{iv(K['tv']['roas_totaal'])}) en drijft zowel winkel als online. Online en offline versterken elkaar: dit rapport pleit niet
voor minder tv, maar voor een eerlijker beeld van wat online doet.</p>
<h2>Wat we adviseren</h2>
<div class="kader donker"><h3 style="color:#fff">Advies voor de budgetronde 2027</h3>
<ol>
<li><b>Beoordeel online kanalen op hun totale effect</b> (winkel + online), niet op de platformcijfers. Gebruik de
ROAS-tabel in hoofdstuk 7 als maatstaf.</li>
<li><b>Verschuif het budget in een eerste, kleine stap van hooguit {vg} per kanaal</b>, bij een gelijk totaalbudget:
meer naar {', '.join(L(c) for c in plus) or '–'}; minder naar {', '.join(L(c) for c in min_) or '–'}. Volgens het
model levert dat {mln(adv['extra_omzet']['med'], 2)} extra omzet per jaar op (90%-interval € {iv(adv['extra_omzet'], mlnk, d=2)} mln),
met {pct(adv['kans_beter'])} kans op verbetering. {"Dat is een kleine, maar vrij zekere winst." if adv['kans_beter'] >= 0.9 else "Dat is een kleine winst die niet zeker is; daarom een kleine stap en na een kwartaal opnieuw meten."}</li>
<li><b>Is er ruimte voor 10% meer budget</b> ({mln(0.1 * BUD['huidig_totaal'], 2)} per jaar), dan levert dat volgens het
model {mln(up['extra_omzet']['med'], 2)} extra omzet op (90%-interval € {iv(up['extra_omzet'], mlnk, d=2)} mln), met
{pct(up['kans_beter'])} kans dat het meer is dan nu.</li>
<li><b>Ververs het model elk kwartaal</b> met de nieuwe weekcijfers en stuur bij. Grotere verschuivingen pas na
een tweede meting.</li>
</ol></div>
"""
    inhoud_ += overzicht_kanalen()
    hoofdstuk("h1", "1", "Samenvatting voor de directie", inhoud_, voorwie("dir", "mkt"))


def h_introductie() -> None:
    inhoud_ = f"""
<p class="lead">Swiss Sense wil de slaapexpert zijn die online inspireert en in de winkel verkoopt. Dit onderzoek meet
of die strategie werkt: wat levert het geld voor online reclame op in de winkel?</p>
{h2("h2-aanleiding", "Aanleiding")}
<p>Swiss Sense is een Nederlands familiebedrijf, opgericht in 1918 in Uden, met ruim 120 winkels in vijf landen. In
Nederland verkoopt het bedrijf boxsprings, bedden, matrassen en beddengoed. Bijna alle bedden worden in de winkel
verkocht, na een persoonlijk slaapadvies. Online is de plek waar klanten zich oriënteren en een afspraak maken.</p>
<p>In juli 2025 haalde Swiss Sense ruim € 100 miljoen op om internationaal te groeien en meer te investeren in
digitalisering. In november 2025 startte het online merk Kameo Sleep. Het budget voor online reclame groeit dus,
terwijl de verkoop vooral in de winkel plaatsvindt. Google en Meta rapporteren alleen de aankopen die online worden
gedaan. Daardoor lijkt online reclame weinig op te leveren, en merkzoekopdrachten juist heel veel. De directie
vertrouwt die cijfers niet en wil een onafhankelijke meting.</p>
<div class="kader grijs"><b>Bronnen voor de context.</b> De strategie komt uit openbare bronnen: de website van Swiss
Sense, en vakpers over de herfinanciering en Kameo Sleep. Alles wat niet
openbaar is (omzet, budgetten, effecten) is aangenomen en staat als aanname in de intake (hoofdstuk 3).</div>
{h2("h2-vragen", "Onderzoeksvragen")}
<p><b>Hoofdvraag:</b> hoeveel winkelomzet leveren de online activiteiten van Swiss Sense op, en welke online
activiteiten het meest?</p>
<ol>
<li>Welk deel van de omzet komt door media, en welk deel was er toch geweest?</li>
<li>Wat levert elk kanaal op per euro, in de winkel, online en samen?</li>
<li>Hoe verhouden die uitkomsten zich tot de cijfers die Google en Meta zelf rapporteren?</li>
<li>Hoe lang werkt een campagne na, en waar zit het verzadigingspunt per kanaal?</li>
<li>Hoe kan het budget voor 2027 beter worden verdeeld, en wat levert dat op?</li>
</ol>
{h2("h2-mmm", "Wat is een Media Mix Model?")}
<p>Een Media Mix Model (MMM) verklaart de omzet per week uit alles wat die omzet beïnvloedt: het seizoen, acties en
kortingen, het aantal winkels, het consumentenvertrouwen, het weer, en de inzet van elk mediakanaal. Het model leert
uit vier jaar data hoe de omzet reageert als een kanaal harder of zachter wordt ingezet. Zo kan het de omzet van elke
week opsplitsen in een <b>basis</b> (wat er zonder reclame was verkocht) en een <b>bijdrage per kanaal</b>.</p>
<p>Een MMM heeft geen klik- of klantdata nodig en ziet dus ook omzet in de winkel. Dat maakt het geschikt voor de vraag
van Swiss Sense. Het model houdt rekening met twee dingen die elke marketeer kent:</p>
<ul>
<li><b>Naijleffect</b> (adstock): een tv-campagne werkt nog weken na. Iemand die vandaag een spot ziet, koopt
misschien pas over drie weken een bed.</li>
<li><b>Verzadiging</b> (saturation): de eerste euro's in een kanaal werken het best. Wie het budget verdubbelt, krijgt
niet het dubbele effect.</li>
</ul>
<p>Het model is <b>Bayesiaans</b>: het combineert de data met verwachtingen vooraf (priors) en geeft bij elke uitkomst
aan hoe zeker die is. Daarom staat bij elk getal in dit rapport een interval.</p>
"""
    hoofdstuk("h2", "2", "Introductie", inhoud_, voorwie("dir", "mkt", "an"))


def h_intake() -> None:
    inhoud_ = f"""
<p class="lead">Voor de start van het onderzoek is in een intake vastgelegd wat Swiss Sense wil weten, welke data er
zijn en welke aannames we doen. Hieronder de samenvatting in gewone taal.</p>
{h2("h3-wat", "Wat wil Swiss Sense weten?")}
<p>Swiss Sense geeft steeds meer geld uit aan online reclame: Google, Meta, TikTok, video en banners. De meeste bedden
worden in de winkel verkocht. Google en Meta laten alleen zien wat er online wordt gekocht, dus niemand weet hoeveel
winkelverkoop die online reclame oplevert. Het antwoord bepaalt hoe het mediabudget voor 2027 wordt verdeeld.
Beslismoment: de budgetronde in het eerste kwartaal van 2027.</p>
{h2("h3-hoe", "Wat gaan we doen?")}
<p>We kijken naar vier jaar weekcijfers: omzet, wat er per week aan elk mediakanaal is uitgegeven, de acties en
kortingen, het weer, de feestdagen en het aantal winkels. Het model zoekt uit welk deel van de omzet door elk kanaal
komt. Dat doen we twee keer: voor de omzet in de winkel en voor de omzet online. Zo zien we per kanaal wat het
oplevert in de winkel, online en samen.</p>
{h2("h3-mee", "Wat nemen we mee, en wat niet?")}
<div class="twee-kol"><div>
<h3>Wel</h3>
<ul><li><b>Offline:</b> tv, radio en folders.</li>
<li><b>Online:</b> online video, Meta, TikTok, Google zoeken algemeen, Google Shopping en Performance Max, display,
PR en influencers, Kameo Sleep-campagnes en e-mail.</li>
<li><b>Overige invloeden:</b> korting en acties, Black Friday, het aantal winkels, consumentenvertrouwen, prijzen,
temperatuur, schoolvakanties, feestdagen, salarisweek, mediadruk van concurrenten en het seizoen per maand.</li></ul>
</div><div>
<h3>Bewust niet</h3>
<ul><li><b>Websitebezoek, afspraken en winkelbezoek.</b> Die zijn een gevolg van reclame. Neem je ze mee, dan
"verklaart" het model de omzet met het winkelbezoek en lijkt het alsof de reclame niets doet.</li>
<li><b>Google zoeken op de merknaam.</b> Mensen die "Swiss Sense" intypen, waren al op weg; tv drijft dat zoeken. Het
model zou tv-effect aan merkzoeken toeschrijven.</li>
<li><b>Affiliate.</b> De kosten zijn een commissie op de verkoop en stijgen dus vanzelf mee met de omzet.</li>
<li><b>De opbrengst die Google en Meta zelf rapporteren.</b> Alleen gebruikt om te vergelijken.</li></ul>
</div></div>
{h2("h3-aannames", "Welke aannames doen we?")}
<p>Swiss Sense publiceert geen omzet, mediabudgetten of interne cijfers. Die zijn in dit voorbeeld ingevuld met
onderbouwde schattingen:</p>
{tabel(["Onderwerp", "Aanname", "Waarom"], [
    ["Omzet", "Ongeveer € 200 miljoen per jaar in Nederland, waarvan 82,5% in de winkel", "Passend bij ruim 70 winkels; concurrent Beter Bed had ruim € 220 miljoen omzet"],
    ["Mediabudget", "Ongeveer € 16 miljoen per jaar, tv het grootste kanaal (ruim een derde)", "Gangbaar voor een winkelketen met landelijke tv-campagnes"],
    ["Seizoen", "Volgt de zoekinteresse in 'swiss sense' (Google Trends)", "Pieken in januari, augustus en november zijn openbaar zichtbaar"],
    ["Budgetadvies", "Totaal budget gelijk, ook ±10% bekeken; tv niet onder 60% van nu; geen kanaal meer dan verdubbelen", "Realistische grenzen voor één budgetronde"],
    ["Meta-proef", "In het voorjaar van 2025 stond Meta 6 weken uit in 20% van de regio's", "Een meting die Swiss Sense al heeft; gebruikt als ijkpunt"],
])}
{h2("h3-letop", "Waar moeten we op letten?")}
<ul><li>Tv en radio lopen meestal in dezelfde weken; het model kan ze daardoor moeilijk uit elkaar houden.</li>
<li>Het budget voor Google zoeken en Shopping beweegt mee met de vraag: in drukke weken wordt meer uitgegeven. Het
model moet voorkomen dat het die kanalen de eer geeft voor omzet die er toch was.</li>
<li>Kameo Sleep startte in dezelfde maanden als de nieuwe winkels. Die twee effecten zijn lastig te scheiden.</li></ul>
<p class="klein">De volledige intake staat in <code>mmm-workspace/intake.md</code>.</p>
"""
    hoofdstuk("h3", "3", "De intake in het kort", inhoud_, voorwie("dir", "mkt"))


def h_opzet() -> None:
    stappen = [("Vraag", "Wat wil Swiss Sense weten en welke beslissing hangt ervan af? (intake)"),
               ("Data", "Vier jaar weekcijfers verzamelen, controleren en klaarzetten"),
               ("Causale opzet", "Bepalen wat wel en niet in het model mag, zodat het effect van media niet wordt weggemeten"),
               ("Verwachtingen vooraf", "Per kanaal vastleggen wat redelijk is (priors), en controleren wat dat betekent in euro's"),
               ("Model", "Twee modellen schatten: winkelomzet en online omzet"),
               ("Controle", "Is het rekenwerk betrouwbaar gegaan? Past het model bij de data?"),
               ("Validatie", "Voorspelt het model weken die het niet heeft gezien?"),
               ("Budget", "Wat gebeurt er met de omzet als het budget anders wordt verdeeld?")]
    st = "".join(f'<div class="stap"><span class="n">{i}</span><b>{t}</b>{u}</div>'
                 for i, (t, u) in enumerate(stappen, 1))
    inhoud_ = f"""
<p class="lead">We hebben twee Media Mix Modellen gebouwd met dezelfde opbouw: één voor de omzet in de winkel en één
voor de omzet online. Samen laten ze per kanaal zien wat het oplevert, en waar.</p>
{h2("h4-stappen", "De stappen van het onderzoek")}
<div class="stappen">{st}</div>
{h2("h4-twee", "Twee modellen: winkel en online")}
<p>De hoofdvraag gaat over de winkel. Daarom is de <b>winkelomzet</b> het hoofdmodel. Een tweede model met precies
dezelfde kanalen en invloeden verklaart de <b>online omzet</b>. Tellen we de twee bij elkaar op, dan zien we per kanaal
de totale opbrengst en welk deel daarvan in de winkel landt. Het alternatief was één model op de totale omzet; dan
hadden we de hoofdvraag (hoeveel landt er in de winkel?) niet kunnen beantwoorden.</p>
{h2("h4-opbouw", "Hoe het model de omzet opbouwt")}
<p>Het model splitst de omzet van elke week in drie delen:</p>
<div class="kader grijs">
<p style="margin:0"><b>omzet in een week</b> = <b>basis</b> + <b>bijdrage van elk mediakanaal</b> + toeval</p>
<ul style="margin:2mm 0 0">
<li><b>Basis</b>: wat er zonder reclame was verkocht. Die bestaat uit een rustig meebewegend basisniveau (groei,
merkkracht, nieuwe winkels), het seizoen per maand, en invloeden als acties, Black Friday, feestdagen, vakanties,
het weer en het consumentenvertrouwen.</li>
<li><b>Bijdrage per kanaal</b>: per kanaal wordt de besteding eerst uitgesmeerd over de weken erna (naijleffect) en
daarna afgevlakt (verzadiging: hoe meer je uitgeeft, hoe minder elke extra euro oplevert).</li>
<li><b>Toeval</b>: wat het model niet kan verklaren. Het model houdt rekening met af en toe een uitschieter.</li>
</ul></div>
<p>De wiskundige beschrijving staat in bijlage A.</p>
{h2("h4-ijk", "Een ijkpunt van buiten: de Meta-proef")}
<p>Een Media Mix Model leert alleen van hoe omzet en mediabudget samen bewegen. Dat is samenhang, geen bewijs van
oorzaak en gevolg. Een proef geeft wél direct bewijs. Swiss Sense heeft in het voorjaar van 2025 Meta een aantal weken
uitgezet in een deel van de regio's en gemeten hoeveel omzet er wegviel. Die uitkomst is als ijkpunt in beide modellen
meegenomen. Het model moet die gemeten opbrengst van Meta zo goed mogelijk terugvinden. Dat maakt vooral Meta, en via
Meta de andere online kanalen, beter meetbaar. In dit onderzoek zijn verder geen nieuwe proeven gepland.</p>
{h2("h4-betrouwbaar", "Hoe we de betrouwbaarheid toetsen")}
<ul>
<li><b>Rekenwerk</b>: komen de vier losse rekenrondes op hetzelfde uit, en is het rekenwerk nergens ontspoord?
(bijlage B)</li>
<li><b>Passing</b>: hoe goed volgt het model de werkelijke weekomzet? (hoofdstuk 7)</li>
<li><b>Voorspellen</b>: we laten het model weken voorspellen die het niet heeft gezien, drie keer op een ander moment
(cross-validatie, bijlage E).</li>
<li><b>Blinde toets</b>: omdat de data synthetisch zijn, weten we de echte effecten. Die zijn pas na afloop vergeleken
met de uitkomsten van het model (bijlage F).</li>
</ul>
"""
    hoofdstuk("h4", "4", "Onderzoeksopzet", inhoud_, voorwie("mkt", "an"))


def h_data() -> None:
    o = OMZ
    jaren = [r for r in o["per_jaar"] if 2023 <= r["j"] <= 2026]
    rijen = [[str(r["j"]), mln(r["omzet_winkel"]), mln(r["omzet_online"]),
              mln(r["omzet_winkel"] + r["omzet_online"]), pct(r["omzet_online"] / (r["omzet_winkel"] + r["omzet_online"]), 1)]
             for r in jaren]
    bj = {r["j"]: r for r in o["besteding_per_jaar_kanaal"]}
    kanrijen = []
    for c in BETAALD:
        kanrijen.append([L(c), "offline" if c in OFFL else "online",
                         *[mln(bj[j].get(c, 0), 2) for j in (2023, 2024, 2025, 2026)]])
    for c in ("search_brand", "affiliate"):
        if c in bj[2023]:
            kanrijen.append([L(c) + " <span class='klein'>(niet in model)</span>", "online",
                             *[mln(bj[j].get(c, 0), 2) for j in (2023, 2024, 2025, 2026)]])
    inhoud_ = f"""
<p class="lead">Het model gebruikt 208 weken aan cijfers, van december 2022 tot en met december 2026. Elke week bevat de
omzet in de winkel en online, de besteding per mediakanaal, en de invloeden buiten de media om.</p>
<div class="kader rand"><b>Fictieve, maar herkenbare data.</b> De cijfers zijn synthetisch. Het patroon is wel zo
dicht mogelijk bij Swiss Sense gehouden: het seizoen en de groei volgen de zoekinteresse in "swiss sense" in Google
Trends, de campagnes en acties volgen wat openbaar zichtbaar was, en het aantal winkels volgt de openingen. Hoe de data
zijn gemaakt staat in <code>docs/swiss-sense/ontwerp-dataset.md</code>.</div>
{h2("h5-omzet", "Omzet en seizoen")}
{fig("f00_trends", "Omzet volgt de zoekinteresse in Swiss Sense.", "Maandomzet (winkel + online) en Google Trends voor 'swiss sense', allebei geïndexeerd op 100 = gemiddelde. De pieken in januari, augustus en november komen in beide terug.")}
{tabel(["Jaar", "Winkel", "Online", "Totaal", "Aandeel online"], rijen, {1, 2, 3, 4})}
<p class="klein">2022 (twee weken) en de laatste weken van 2026 vallen buiten de jaartotalen.</p>
{fig("f01_omzet_per_jaar", "Omzet per jaar, winkel en online.", "Het online aandeel groeit langzaam, maar de winkel blijft verreweg het grootste verkoopkanaal.")}
{h2("h5-media", "Mediabestedingen")}
<p>Swiss Sense gaf in deze periode gemiddeld {mln(o['media_per_jaar'])} per jaar uit aan media. Daarvan zit
{mln(o['media_in_model_per_jaar'])} in de kanalen van het model; het verschil is merkzoeken en affiliate (zie hoofdstuk 6).</p>
{fig("f02_mediamix", "Mediamix per jaar.", "Tv is het grootste kanaal. Het aandeel online groeit, met TikTok vanaf 2024 en Kameo Sleep vanaf eind 2025.")}
{tabel(["Kanaal", "Soort", "2023", "2024", "2025", "2026"], kanrijen, {2, 3, 4, 5})}
{fig("f03_besteding_tijd", "Besteding per week.", "Tv, radio en online video lopen in golven (flights); zoeken en Shopping lopen het hele jaar door en volgen de vraag.")}
{h2("h5-overig", "Overige invloeden")}
{tabel(["Invloed", "Wat het is", "Bron (patroon)"], [
    ["Korting en extra korting", "Gemiddelde korting in de week, en extra actiekorting", "Actiekalender (website, Wayback Machine)"],
    ["Black Friday", "De Black Friday-week", "Kalender"],
    ["Aantal winkels", "Winkels in Nederland per week", "Openingen uit nieuwsberichten"],
    ["Consumentenvertrouwen", "Bereidheid tot grote aankopen", "CBS"],
    ["Prijsindex", "Prijzen woninginrichting", "CBS"],
    ["Temperatuur", "Gemiddelde temperatuur in de week", "KNMI"],
    ["Feestdagen, vakanties, salarisweek", "Kalenderinvloeden", "Rijksoverheid, kalender"],
    ["Mediadruk concurrenten", "Inzet van concurrenten in reclame (index)", "Aanname"],
    ["Maand van het jaar", "Het seizoen per maand", "Kalender"],
])}
{h2("h5-audit", "Controle van de data")}
<p>Voor het modelleren is de dataset door een vaste controle (de data-audit) gehaald. <b>Er zijn geen blokkerende
fouten gevonden.</b> Er zijn 16 waarschuwingen; de belangrijkste en wat we ermee hebben gedaan:</p>
{tabel(["Waarschuwing", "Wat het betekent", "Wat we ermee doen"], [
    ["Veel te schatten parameters voor 208 weken (3,3 waarnemingen per parameter)", "De data alleen kunnen niet elk kanaal precies bepalen", "Verwachtingen vooraf per kanaal (hoofdstuk 6), en eerlijke intervallen"],
    ["Kameo Sleep en het aantal winkels bewegen sterk samen", "Het model kan die effecten slecht scheiden", "Kameo apart beoordelen; voorzichtig met conclusies"],
    ["Sterk seizoen", "Seizoen kan voor media worden aangezien", "Seizoen per maand en een beweeglijk basisniveau in het model"],
    ["Uitschieter in de Black Friday-week van 2025", "Uitzonderlijk hoge omzet", "Black Friday als aparte invloed; model met ruimte voor uitschieters"],
    ["Folders ontbreken in 3 weken", "Gat in de data", "Opgevuld met het gemiddelde van de twee weken ervoor en erna"],
    ["Geen proef voor 10 van de 11 kanalen", "Alleen Meta is direct gemeten", "Meta-proef als ijkpunt; andere kanalen leunen meer op de data en de verwachtingen vooraf"],
])}
<p class="klein">Het volledige auditrapport staat in <code>mmm-workspace/audit/</code>.</p>
{h2("h5-voorbereiding", "Voorbereiding van de data")}
<ul>
<li><b>Folders</b>: drie ontbrekende weken opgevuld met het gemiddelde van de omliggende weken.</li>
<li><b>Meta</b>: vanaf juni 2024 werd een euro bij Meta merkbaar duurder in bereik (de prijs per 1.000 vertoningen
steeg ongeveer 11% ten opzichte van de andere kanalen). Om appels met appels te vergelijken is de Meta-besteding vanaf
die week daarvoor gecorrigeerd.</li>
<li><b>Schaal</b>: invloeden als temperatuur en consumentenvertrouwen zijn omgezet naar een gelijke schaal, zodat het
model ze eerlijk kan vergelijken.</li>
<li><b>Maanden</b>: per week staat welk deel in welke maand valt, zodat het seizoen per maand kan worden geschat.</li>
</ul>
"""
    hoofdstuk("h5", "5", "Opgenomen data", inhoud_, voorwie("mkt", "an"))


def h_besluiten() -> None:
    v = A.get("varianten") or []
    inhoud_ = f"""
<p class="lead">Een Media Mix Model is niet neutraal: elke keuze in de opzet beïnvloedt de uitkomst. Hieronder staan alle
belangrijke keuzes, met de reden, het alternatief en het gevolg.</p>
{h2("h6-wat", "Wat zit er wel en niet in het model")}
{tabel(["Besluit", "Waarom", "Alternatief en gevolg"], [
    ["Websitebezoek, afspraken en winkelbezoek <b>niet</b> in het model", "Dit zijn tussenstappen: reclame leidt tot bezoek, bezoek tot verkoop. Wie ze meeneemt, meet het effect van reclame weg.", "Meenemen zou de passing verbeteren, maar de media-effecten bijna op nul zetten."],
    ["Merkzoeken (Google op 'Swiss Sense') <b>niet</b> als kanaal", "Mensen die op de merknaam zoeken waren al onderweg, vaak door tv. Het budget volgt de vraag.", "Meenemen zou merkzoeken een zeer hoge ROAS geven die eigenlijk van tv en het merk komt."],
    ["Affiliate <b>niet</b> als kanaal", "De kosten zijn een commissie per verkoop en stijgen dus mee met de omzet.", "Meenemen zou oorzaak en gevolg omdraaien."],
    ["E-mail <b>wel</b>, maar zonder kosten", "E-mail heeft effect, maar geen mediabudget. Gemeten in aantallen verzonden mails.", "Voor e-mail is geen ROAS te berekenen; wel een bijdrage."],
    ["Kameo Sleep-campagnes als eigen kanaal", "Een nieuw merk met een eigen budget sinds november 2025", "Met maar ruim een jaar data is dit kanaal onzeker."],
], klasse="smal")}
{h2("h6-verwachting", "Verwachtingen vooraf (priors)")}
<p>Een Bayesiaans model begint met een verwachting per kanaal en past die aan op basis van de data. Wij hebben die
verwachting uitgedrukt in de taal van de marketeer: <b>de opbrengst per euro (ROAS)</b>. Voor elk betaald kanaal is
vooraf een ROAS rond {dec(A['roas_prior']['winkel']['mediaan'], 1)} in de winkel en rond
{dec(A['roas_prior']['online']['mediaan'], 1)} online verwacht, met ruime marges: van ongeveer een vijfde tot vier keer
die waarde. <b>Elk kanaal krijgt dezelfde verwachting.</b> Zo bevoordelen we geen enkel kanaal vooraf; verschillen
tussen kanalen komen uit de data.</p>
<p>Waarom zo? In een eerste versie van het model waren de verwachtingen vooraf ruimer. Het model gaf toen de eer voor
drukke weken aan de kanalen die in drukke weken meer budget krijgen, zoals Google zoeken en Shopping, met
onwaarschijnlijk hoge opbrengsten als gevolg. Een verwachting in ROAS-termen remt dat af: het model heeft dan sterk
bewijs nodig voordat het een kanaal een uitzonderlijk hoge opbrengst geeft. Het gevolg: uitkomsten zijn wat
voorzichtiger, en bij kanalen met weinig data liggen ze dichter bij de verwachting vooraf (zie bijlage C).</p>
{h2("h6-seizoen", "Seizoen en basisniveau")}
<p>De omzet van Swiss Sense is sterk seizoensgebonden: pieken in januari, augustus en november, dalen in juni en
december. Omdat het budget voor zoeken en Shopping met die vraag meebeweegt, is het belangrijk dat het model het
seizoen goed kent. Anders wordt seizoen voor media-effect aangezien. We hebben daarom gekozen voor:</p>
<ul><li><b>Een eigen niveau per maand</b> in plaats van alleen vloeiende seizoensgolven, zodat scherpe pieken
(januari, november) goed worden gevangen.</li>
<li><b>Een rustig meebewegend basisniveau</b> dat over een jaar of langer kan stijgen of dalen. Zo hoeft het model
groei van het merk of extra winkels niet aan media toe te schrijven.</li></ul>
{h2("h6-varianten", "Vier varianten vergeleken")}
<p>We hebben vier varianten van het winkelmodel geschat en de beste gekozen op drie criteria: is het rekenwerk
betrouwbaar, zijn de uitkomsten aannemelijk, en hoe goed voorspelt het de laatste 13 weken die het niet heeft gezien?
De echte effecten (die bij synthetische data bekend zijn) zijn bij deze keuze <b>niet</b> gebruikt.</p>
{tabel(["Variant", "Opbouw", "Rekenwerk", "Aannemelijk?", "Voorspelling 13 weken", "Keuze"], [
    ["A", "ROAS-verwachting, vloeiend seizoen", "niet betrouwbaar (250 ontsporingen, R-hat 1,33)", "nee", "–", "afgewezen"],
    ["B", "A + beweeglijk basisniveau", "net op de grens (10 ontsporingen)", "nee: Google zoeken ROAS 27", "–", "afgewezen"],
    ["C", "B + seizoen per maand", "in orde (0 ontsporingen, R-hat 1,01)", "ja", "R² 0,84, gemiddelde afwijking 6,6%", "<b>gekozen</b>"],
    ["D", "C zonder beweeglijk basisniveau", "niet betrouwbaar (8 ontsporingen, R-hat 1,02)", "nee: Kameo ROAS 20", "R² 0,81", "afgewezen"],
], klasse="smal")}
<p class="klein">R² (welk deel van de schommelingen in de omzet verklaart het model; 1 is perfect). Ontsporingen
(divergenties) en R-hat zijn controles op het rekenwerk; zie bijlage G.</p>
{h2("h6-online", "Het online model: strakkere verwachting voor zoeken en Shopping")}
<p>Het online model is eerst met dezelfde opbouw geschat als het winkelmodel. Het rekenwerk was in orde, maar de vaste
controle op aannemelijkheid sloeg aan: het model schreef 67% van de online omzet toe aan media (norm: onder ongeveer
60%), en Google zoeken algemeen kreeg daarvan bijna 58%, met een online ROAS van ruim 10. Dat is precies het risico dat
in de intake was voorzien: het budget voor zoeken en Shopping volgt de vraag, dus in drukke weken lijkt het alsof die
kanalen de omzet maken.</p>
<p>Daarom hebben we voor alleen deze twee kanalen de verwachting vooraf strakker gemaakt (breedte 0,5 in plaats van 0,8;
dezelfde mediaan). De data kunnen een hogere opbrengst nog steeds laten zien, maar daar is dan sterker bewijs voor nodig.
Met deze aanpassing komt het online model door alle controles: {pct(OMZ['media_aandeel_online']['med'])} van de online omzet door media, en geen kanaal dat
het media-effect domineert. Ook deze keuze is gemaakt zonder de echte effecten te gebruiken.</p>
{h2("h6-budget", "Uitgangspunten voor het budgetadvies")}
{tabel(["Uitgangspunt", "Waarom"], [
    ["Basis: de laatste 52 weken", "Het recentste beeld van de mix en de prijzen"],
    ["Elk kanaal houdt zijn eigen weekpatroon en wordt met één factor op- of afgeschaald", "Een advies dat het mediaplan kan uitvoeren, niet een theoretisch optimum per week"],
    ["Tv minimaal 60% van het huidige niveau", "Tv bouwt het merk; te snel afbouwen heeft effecten die een model van vier jaar niet ziet"],
    ["Geen kanaal meer dan verdubbelen", "Buiten het bereik van de data wordt het model onbetrouwbaar"],
    ["E-mail, merkzoeken en affiliate buiten de herverdeling", "Geen ROAS of geen echt keuzebudget"],
    ["Stappen van 10%, 25%, 50% en vrij (0–2×) per kanaal", "Zien wat kleine en grote verschuivingen opleveren, en hoeveel zekerheid erbij hoort"],
])}
"""
    hoofdstuk("h6", "6", "Besluiten in de modelopzet", inhoud_, voorwie("mkt", "an"))


def roas_tekst(q: dict | None) -> str:
    return "–" if not q else f"{dec(q['med'])} <span class='iv-in'>({iv(q)})</span>"


def rondes_tekst(cv: dict) -> str:
    fs = [f for f in cv["folds"] if f.get("r2_holdout") is not None]
    if len(fs) < 2:
        return ""
    slecht = min(fs, key=lambda f: f["r2_holdout"])
    rest = [f for f in fs if f is not slecht]
    return (f"Het verschil komt vooral uit ronde {slecht['fold']} (voorspelling {slecht['test_start'][:10]} tot "
            f"{slecht['test_end'][:10]}, geschat op {slecht['train_periods']} weken): R² {dec(slecht['r2_holdout'])}, "
            f"afwijking {pct(slecht['mape_holdout'], 1)}. De andere rondes, met meer data, voorspelden goed: "
            + ", ".join(f"R² {dec(f['r2_holdout'])} (afwijking {pct(f['mape_holdout'], 1)})" for f in rest)
            + ". Het model wordt dus beter naarmate er meer weken bij komen; ook daarom het advies om het elk "
            "kwartaal te verversen.")


def h_resultaten() -> None:
    dw, do = A["decompositie"]["winkel"], A["decompositie"]["online"]
    mw, mo = OMZ["media_aandeel_winkel"], OMZ["media_aandeel_online"]
    # bijdrage per kanaal
    rij_b = []
    for c in sorted(KAN, key=lambda c: -K[c]["bijdrage_totaal_per_jaar"]["med"]):
        k = K[c]
        rij_b.append([L(c), "offline" if c in OFFL else "online",
                      mln(k["bijdrage_winkel_per_jaar"]["med"], 2), mln(k["bijdrage_online_per_jaar"]["med"], 2),
                      f"{mln(k['bijdrage_totaal_per_jaar']['med'], 2)} <span class='iv-in'>({iv(k['bijdrage_totaal_per_jaar'], mlnk, d=2)})</span>",
                      pct(k["aandeel_winkel"]["med"])])
    rij_r = []
    for c in ROAS_SORT:
        k = K[c]
        rij_r.append([L(c), mln(k["besteding_per_jaar"], 2), roas_tekst(k["roas_winkel"]), roas_tekst(k["roas_online"]),
                      f"<b>{dec(k['roas_totaal']['med'])}</b> <span class='iv-in'>({iv(k['roas_totaal'])})</span>",
                      breedte(k["roas_totaal"])])
    for g, naam in ((G_ON, "§Online samen"), (G_OFF, "§Offline samen")):
        rt = g.get("roas_totaal_excl_email") or g.get("roas_totaal")
        rij_r.append([naam, mln(g["besteding_per_jaar"], 2), roas_tekst(g.get("roas_winkel_excl_email")),
                      roas_tekst(g.get("roas_online_excl_email")), roas_tekst(rt), breedte(rt)])
    hoog = [c for c in ROAS_SORT if K[c]["roas_totaal"]["p05"] > 1]
    plat = A["platform"]
    rij_p = []
    for c in ("meta", "search_generic", "shopping_pmax", "search_brand", "affiliate"):
        p = plat.get(c)
        if not p:
            continue
        rij_p.append([L(c), dec(p["platform_roas"]), roas_tekst(p["mmm_roas_online"]), roas_tekst(p["mmm_roas_totaal"]),
                      "niet in het model (zie hoofdstuk 6)" if p["mmm_roas_totaal"] is None else
                      ("platform rapporteert minder" if p["platform_roas"] < p["mmm_roas_totaal"]["med"] else "platform rapporteert meer")])
    hw = sorted(KAN, key=lambda c: -K[c]["halfwaarde_weken"]["med"])
    cv = A.get("cv")
    cvtekst = ""
    if cv:
        cvtekst = f"""
{h2("h7-cv", "Voorspelt het model weken die het niet kent?")}
<p>We hebben het winkelmodel drie keer geschat op een deel van de data en het daarna de volgende 13 weken laten
voorspellen (cross-validatie). Gemiddeld verklaart het model in die onbekende weken {pct(cv['r2_cv'])} van de
schommelingen (R²), met een gemiddelde afwijking van {pct(cv['mape_cv'], 1)} per week. In de weken waarop het is
geschat was dat {pct(cv['r2_train_mean'])}.
{"Het verschil is klein: het model leert de echte patronen en niet het toeval." if cv['overfit_gap'] <= 0.1 else
 ("Het verschil is aanwezig maar acceptabel (norm: maximaal 0,2): het model voorspelt redelijk, maar niet perfect." if cv['overfit_gap'] <= 0.2 else
  "Het verschil is groot (norm: maximaal 0,2): het model past de bekende weken beter dan het nieuwe weken voorspelt. Wees voorzichtig met fijne verschillen.")}
{rondes_tekst(cv)} Details per ronde staan in bijlage E.</p>
{fig("f17_cv", "Voorspelling van onbekende weken.", "Per ronde de voorspelling (lijn en 90%-band) tegen de werkelijke winkelomzet (punten).")}"""
    inhoud_ = f"""
<p class="lead">Het model verklaart de weekomzet goed. Ongeveer {pct(mw['med'])} van de winkelomzet en
{pct(mo['med'])} van de online omzet komt door media. De online kanalen leveren samen
{mln(G_ON['winkel']['med'])} per jaar op in de winkel.</p>
{h2("h7-passing", "Hoe goed past het model?")}
<p>Het winkelmodel verklaart {pct(FW['r2'])} van de schommelingen in de weekomzet (R²), met een gemiddelde afwijking
van {pct(FW['mape'], 1)} per week. Van de werkelijke weken valt {pct(FW['dekking_90'])} binnen de 90%-band van het
model; bij een eerlijk model is dat ongeveer 90%. Het online model verklaart {pct(FO['r2'])}, met een gemiddelde
afwijking van {pct(FO['mape'], 1)}. Online omzet schommelt meer van week tot week en is daardoor lastiger te verklaren.</p>
{fig("f04_fit_winkel", "Winkelomzet: model en werkelijkheid.", "De lijn is de schatting van het model, de band het 90%-interval, de punten de werkelijke weekomzet.")}
{fig("f04_fit_online", "Online omzet: model en werkelijkheid.", "Zelfde opbouw als hierboven.")}
{h2("h7-opbouw", "Waar komt de omzet vandaan?")}
<p>Het grootste deel van de omzet is <b>basis</b>: omzet die er ook zonder reclame was geweest, door merkbekendheid, het
seizoen, de winkels en de acties. Bij de winkel komt {pct(mw['med'])} door media (90%-interval {iv(mw, pct)}); online is
dat {pct(mo['med'])} ({iv(mo, pct)}). Online kopers zijn dus gevoeliger voor reclame, maar in euro's is de winkel veel
groter.</p>
{fig("f05_decompositie_winkel", "Opbouw van de winkelomzet per week.", "Basis (grijs), offline media (antraciet) en online media (rood).")}
{fig("f05_decompositie_online", "Opbouw van de online omzet per week.", "Zelfde opbouw.")}
{h2("h7-kanaal", "Bijdrage per kanaal")}
{fig("f06_bijdrage_kanaal", "Extra omzet per kanaal per jaar, verdeeld over winkel en online.", "De streepjes geven het 90%-interval van het totaal.")}
{tabel(["Kanaal", "Soort", "Winkel", "Online", "Totaal per jaar (90%-interval, mln)", "Deel in winkel"], rij_b, {2, 3, 4, 5}, "smal")}
{h2("h7-roas", "Opbrengst per euro (ROAS)")}
<p>De ROAS is de extra omzet per euro mediabudget, winkel en online samen. Bij {len(hoog)} van de {len(BETAALD)}
kanalen ligt ook de voorzichtige ondergrens boven € 1: {', '.join(L(c) for c in hoog) or 'geen'}.</p>
{fig("f07_roas", "ROAS per kanaal, winkel en online samen.", "Middelste schatting met 90%-interval. Rood = online kanaal, antraciet = offline.")}
{tabel(["Kanaal", "Besteding per jaar", "ROAS winkel", "ROAS online", "ROAS totaal", "Zekerheid"], rij_r, {1, 2, 3, 4}, "smal")}
<p class="klein">Tussen haakjes het 90%-interval. "Vrij smal": de bovengrens is minder dan twee keer de ondergrens.
"Breed": twee tot vier keer. "Zeer breed": meer dan vier keer; gebruik dat kanaal niet voor fijne afwegingen.</p>
{h2("h7-winkel", "Hoeveel van online landt in de winkel?")}
<div class="tegels">
{tegel(mln(G_ON['winkel']['med']), 'winkelomzet per jaar door online kanalen', f"90%-interval € {iv(G_ON['winkel'], mlnk)} mln", True)}
{tegel(mln(G_ON['online']['med']), 'online omzet per jaar door online kanalen', f"90%-interval € {iv(G_ON['online'], mlnk)} mln")}
{tegel(pct(G_ON['aandeel_winkel']['med']), 'deel van het online effect dat in de winkel landt', f"90%-interval {iv(G_ON['aandeel_winkel'], pct)}")}
</div>
<p>Online kanalen leveren dus het grootste deel van hun opbrengst in de winkel. Bij offline kanalen is dat
{pct(G_OFF['aandeel_winkel']['med'])}. Tussen de online kanalen zit verschil: het grootste deel in de winkel hebben
{', '.join(f"{L(c)} ({pct(K[c]['aandeel_winkel']['med'])})" for c in sorted(ONLINE, key=lambda c: -K[c]['aandeel_winkel']['med'])[:3])};
het kleinste {', '.join(f"{L(c)} ({pct(K[c]['aandeel_winkel']['med'])})" for c in sorted(ONLINE, key=lambda c: K[c]['aandeel_winkel']['med'])[:2])}.
De intervallen per kanaal zijn breed; het verschil tussen online als geheel en de online verkoop alleen is het
betrouwbaarst.</p>
{fig("f08_aandeel_winkel", "Deel van de opbrengst dat in de winkel landt, per kanaal.", "Middelste schatting met 90%-interval.")}
{h2("h7-platform", "Model tegenover de cijfers van Google en Meta")}
<p>Google en Meta rapporteren zelf een opbrengst per euro, op basis van online aankopen na een klik of vertoning. Het
model meet iets anders: de <b>extra</b> omzet die zonder het kanaal niet was gerealiseerd, in de winkel én online.</p>
{tabel(["Kanaal", "Platform-ROAS", "Model: alleen online", "Model: winkel + online", "Conclusie"], rij_p, {1, 2, 3}, "smal")}
{fig("f12_platform", "Platformcijfers tegenover het model.", "De platformcijfers zien de winkel niet, maar tellen wel aankopen mee die toch waren gedaan.")}
{h2("h7-naijl", "Hoe lang werkt een campagne na?")}
<p>De halfwaardetijd is het aantal weken waarna de helft van het effect van een euro is uitgewerkt. Het langst werken
{L(hw[0])} ({dec(K[hw[0]]['halfwaarde_weken']['med'], 1)} weken) en {L(hw[1])}
({dec(K[hw[1]]['halfwaarde_weken']['med'], 1)} weken) na; het kortst {L(hw[-1])}
({dec(K[hw[-1]]['halfwaarde_weken']['med'], 1)} weken).</p>
{fig("f10_halfwaarde", "Halfwaardetijd per kanaal in weken.", "Middelste schatting met 90%-interval.")}
{h2("h7-verzadiging", "Verzadiging: wat levert de volgende euro op?")}
<p>De gemiddelde ROAS zegt wat het hele budget heeft opgeleverd. Voor een beslissing over méér of minder budget telt de
<b>marginale ROAS</b>: wat levert de volgende euro op bij het huidige niveau? Door verzadiging ligt die altijd lager dan
het gemiddelde. Kanalen met een hoge marginale ROAS hebben ruimte om te groeien; kanalen met een lage marginale ROAS
zitten dicht bij hun plafond.</p>
{fig("f09_responscurves", "Responscurves per kanaal.", "Extra omzet per week (winkel + online) bij elk weekbudget, met 90%-band. De stip is het huidige gemiddelde weekbudget.")}
{fig("f11_mroas", "Marginale ROAS per kanaal bij het huidige budget.", "Wat de volgende euro oplevert, met 90%-interval.")}
{h2("h7-basis", "Seizoen en overige invloeden")}
{fig("f15_seizoen", "Het seizoen in de winkelomzet.", "Seizoensinvloed per week, gemiddeld over de jaren.")}
{fig("f16_controls", "Invloed van acties, kalender en economie.", "Gemiddeld effect in een week waarin de invloed speelt, op de winkelomzet, met 90%-interval.")}
{cvtekst}
"""
    hoofdstuk("h7", "7", "Resultaten", inhoud_, voorwie("mkt", "an"))


def h_interpretatie() -> None:
    on_top = ON_SORT_WINKEL[:3]
    br = [c for c in BETAALD if breedte(K[c]["roas_totaal"]) == "zeer breed"]
    inhoud_ = f"""
<p class="lead">Wat betekenen de uitkomsten voor Swiss Sense? Hieronder de belangrijkste lessen, en waar het model
iets wel en niet kan zeggen.</p>
{h2("h8-online", "Online reclame is ook winkelreclame")}
<p>De kern van dit onderzoek: van wat de online kanalen opleveren, landt ongeveer {pct(G_ON['aandeel_winkel']['med'])} in de
winkel ({mln(G_ON['winkel']['med'])} per jaar; 90%-interval € {iv(G_ON['winkel'], mlnk)} mln). Dat past bij hoe mensen een
bed kopen: ze oriënteren zich online, maken een afspraak en kopen in de winkel. Wie online reclame alleen afrekent op
online verkoop, ziet maar een klein deel van de opbrengst, en zal er dus te weinig in investeren.</p>
<p>De online kanalen met de grootste bijdrage in de winkel zijn {', '.join(L(c) for c in on_top)}. Dat zijn deels
kanalen die mensen inspireren en deels kanalen die mensen helpen die al zoeken. Beide rollen zijn nodig.</p>
{h2("h8-samen", "Online en offline versterken elkaar")}
<p>Tv blijft het grootste kanaal ({mln(K['tv']['bijdrage_totaal_per_jaar']['med'])} per jaar; ROAS
{dec(K['tv']['roas_totaal']['med'])}, 90%-interval {iv(K['tv']['roas_totaal'])}). Tv zorgt voor bekendheid, waardoor
mensen gaan zoeken op de merknaam en sneller klikken op een online advertentie. Het model rekent dat deel van het
effect toe aan tv, omdat merkzoeken bewust niet als kanaal is meegenomen. De conclusie is dus niet "online in plaats
van tv", maar: online verdient meer gewicht dan de platformcijfers doen vermoeden.</p>
{h2("h8-zekerheid", "Hoe zeker zijn de uitkomsten?")}
<ul>
<li><b>De totalen zijn het zekerst.</b> Het totale effect van alle online kanalen samen is beter bepaald dan dat van
één kanaal, omdat de onzekerheden per kanaal elkaar deels opheffen.</li>
<li><b>Meta is het best gemeten kanaal</b>, dankzij de proef die als ijkpunt in het model zit.</li>
<li><b>Bij sommige kanalen is het interval zeer breed</b>: {', '.join(L(c) for c in br) or 'geen'}. Dat zijn kanalen
met weinig budget, weinig variatie of een korte geschiedenis. Neem daar geen grote beslissingen op.</li>
<li><b>De verwachting vooraf telt mee.</b> Bij kanalen waar de data weinig zeggen, ligt de uitkomst dicht bij de
verwachting vooraf (ROAS rond 1 in de winkel). Bijlage C laat per kanaal zien hoeveel de data de verwachting hebben
bijgesteld.</li>
</ul>
{h2("h8-niet", "Wat het model niet kan zeggen")}
<ul>
<li><b>Effecten op lange termijn.</b> Het model meet wat een euro in de weken erna oplevert. Wat reclame over jaren
doet voor de merkwaarde, zit grotendeels in de basis.</li>
<li><b>Welke boodschap werkt.</b> Het model meet kanalen, niet creaties of doelgroepen.</li>
<li><b>Budgetten ver buiten het bekende bereik.</b> Wat een verdubbeling van TikTok doet, is een gok op basis van de
vorm van de curve.</li>
<li><b>Oorzaak en gevolg met zekerheid.</b> Een MMM meet samenhang, gecorrigeerd voor seizoen en andere invloeden.
Alleen bij Meta is dat getoetst aan een proef.</li>
</ul>
"""
    hoofdstuk("h8", "8", "Interpretatie", inhoud_, voorwie("dir", "mkt", "an"))


def h_advies() -> None:
    adv = ADV
    vg = pct(adv["vangrail"])
    hb = BUD["huidig_besteding"]
    rijen = []
    for c in sorted(hb, key=lambda c: -(adv["factor"][c] - 1)):
        f = adv["factor"][c]
        rijen.append([L(c), mln(hb[c], 2), mln(adv["besteding"][c], 2),
                      ("+" if f > 1 else "") + pct(f - 1), dec(K[c]["mroas_totaal"]["med"])])
    rijen.append(["§Totaal", mln(BUD["huidig_totaal"], 2), mln(sum(adv["besteding"].values()), 2), "0%", ""])
    lad = []
    for bf in (0.9, 1.0, 1.1):
        for v in (0.1, 0.25, 0.5, None):
            s = SCEN.get((bf, v))
            if not s:
                continue
            lad.append([("−10%" if bf < 1 else "+10%" if bf > 1 else "gelijk"),
                        "vrij (0–2×)" if v is None else "±" + pct(v),
                        f"{mln(s['extra_omzet']['med'], 2)} <span class='iv-in'>({iv(s['extra_omzet'], mlnk, d=2)})</span>",
                        pct(s["kans_beter"])])
    nr = BUD["naar_rato"]
    inhoud_ = f"""
<p class="lead">Het advies: beoordeel online kanalen op wat ze in de winkel én online opleveren, en verschuif het budget
in kleine, gecontroleerde stappen naar de kanalen waar de volgende euro het meest oplevert.</p>
{h2("h9-maatstaf", "1. Een nieuwe maatstaf voor online")}
<p>Gebruik voor online kanalen de totale ROAS uit dit rapport (hoofdstuk 7) als maatstaf, niet de platformcijfers.
Concreet: neem in de maandrapportage naast de platform-ROAS een kolom "MMM-ROAS winkel + online" op, en spreek doelen
af op die kolom. Zo krijgt het online team erkenning voor de winkelverkoop die het genereert.</p>
{h2("h9-budget", "2. Herverdeling bij een gelijk budget")}
<p>We hebben doorgerekend wat er gebeurt als het budget van {mln(BUD['huidig_totaal'])} (laatste 52 weken) anders wordt
verdeeld. Per kanaal mag het budget stap voor stap meer veranderen: eerst hooguit 10%, dan 25%, dan 50%, en ten slotte
vrij tussen nul en het dubbele. Hoe groter de stap, hoe meer het model belooft, maar ook hoe verder je buiten het
bekende bereik komt en hoe minder zeker de uitkomst is.</p>
{fig("f13_budgetladder", "Extra omzet per jaar bij elke stapgrootte.", "Middelste schatting met 90%-interval, bij een budget van 10% lager, gelijk en 10% hoger.")}
{tabel(["Totaal budget", "Ruimte per kanaal", "Extra omzet per jaar (90%-interval, mln)", "Kans op verbetering"], lad, {2, 3}, "smal")}
<p>Ter vergelijking: het hele budget naar rato 10% verhogen levert {mln(nr['1.1']['med'], 2)} extra omzet op
(90%-interval € {iv(nr['1.1'], mlnk, d=2)} mln), bij {mln(0.1 * BUD['huidig_totaal'], 2)} extra kosten.</p>
<div class="kader donker"><h3 style="color:#fff">Aanbevolen eerste stap: hooguit {vg} per kanaal, gelijk budget</h3>
<p>Volgens het model levert dat {mln(adv['extra_omzet']['med'], 2)} extra omzet per jaar op (90%-interval
€ {iv(adv['extra_omzet'], mlnk, d=2)} mln), met {pct(adv['kans_beter'])} kans dat het beter is dan nu. Een kleine stap
houdt het risico laag: de nieuwe verdeling blijft dicht bij wat het model kent, en na een kwartaal is te zien of het
werkt.</p></div>
{fig("f14_allocatie", "Huidige en aanbevolen besteding per kanaal.", f"Aanbevolen = de herverdeling met hooguit {vg} per kanaal bij een gelijk budget.")}
{tabel(["Kanaal", "Nu (52 weken)", "Advies", "Verschil", "Marginale ROAS nu"], rijen, {1, 2, 3, 4}, "smal")}
<p class="klein">Marginale ROAS: wat de volgende euro in dit kanaal oplevert bij het huidige budget (winkel + online).
Het advies schuift geld van kanalen met een lage naar kanalen met een hoge marginale ROAS.</p>
{h2("h9-risico", "3. Wat zijn de risico's?")}
<ul>
<li><b>Het model kan ernaast zitten.</b> Zelfs de aanbevolen kleine stap heeft {pct(1 - adv['kans_beter'])} kans
dat hij niets oplevert of iets kost. Daarom stap voor stap, met een meting na elk kwartaal.</li>
<li><b>Tv en het merk.</b> Het model ziet effecten op lange termijn maar beperkt. Bouw tv niet verder af dan de
uitgangspunten toestaan (minimaal 60% van het huidige niveau).</li>
<li><b>Kanalen met een zeer breed interval</b> krijgen in het advies hooguit de kleine stap. Grotere stappen pas als
een nieuwe meting ze zekerder maakt.</li>
</ul>
{h2("h9-ritme", "4. Ververs het model elk kwartaal")}
<p>Een Media Mix Model is geen eenmalige meting. Elk kwartaal komen er 13 weken data bij, en daarmee worden de
uitkomsten zekerder en zie je of een verschuiving heeft gewerkt. Voorstel:</p>
{tabel(["Moment", "Wat", "Wie"], [
    ["Elke maand", "Mediabestedingen en omzet per week bijwerken in de datatabel", "Data-analist"],
    ["Elk kwartaal", "Model opnieuw schatten, controles bekijken, uitkomsten vergelijken met het vorige kwartaal", "Data-analist"],
    ["Elk kwartaal", "Budgetvoorstel voor het volgende kwartaal op basis van de nieuwe uitkomsten", "Marketing"],
    ["Elk half jaar", "Bespreking met de directie: maatstaf, budgetverdeling en grote keuzes", "Directie en marketing"],
])}
"""
    hoofdstuk("h9", "9", "Advies", inhoud_, voorwie("dir", "mkt"))


def h_beperkingen() -> None:
    inhoud_ = f"""
<p class="lead">Elk model is een vereenvoudiging. Dit zijn de belangrijkste beperkingen, en wat ze betekenen voor de
conclusies.</p>
{tabel(["Beperking", "Wat het betekent", "Gevolg voor de conclusie"], [
    ["Synthetische data", "Dit is een voorbeeld; de cijfers zijn niet van Swiss Sense", "Gebruik de uitkomsten niet voor echte beslissingen. Met echte data werkt de methode hetzelfde."],
    ["208 weken voor veel kanalen", "Per kanaal is er beperkt bewijs", "Intervallen per kanaal zijn breed; totalen zijn betrouwbaarder dan details"],
    ["Verwachtingen vooraf tellen mee", "Bij kanalen met weinig data liggen de uitkomsten dicht bij de verwachting", "Zie bijlage C per kanaal; daar is het model voorzichtig"],
    ["Budget volgt de vraag bij zoeken en Shopping", "Het model kan seizoen voor media-effect aanzien", "Aangepakt met seizoen per maand, een beweeglijk basisniveau en strakkere verwachtingen voor deze kanalen; een restrisico blijft"],
    ["Alleen Meta getoetst met een proef", "De andere kanalen zijn alleen uit samenhang geschat", "Meta is het zekerst gemeten kanaal"],
    ["Kameo Sleep pas sinds eind 2025", "Ruim een jaar data, en tegelijk met nieuwe winkels", "Het effect van Kameo is onzeker"],
    ["Lange termijn", "Effecten op merkwaarde over jaren zitten in de basis", "De opbrengst van tv en merkcampagnes is eerder te laag dan te hoog ingeschat"],
    ["Landelijk model", "Geen verschillen tussen regio's", "Regionale verschillen in winkeldichtheid blijven buiten beeld"],
], klasse="smal")}
{h2("h10-blind", "Een eerlijke kanttekening bij de blinde toets")}
<p>Omdat de data synthetisch zijn, zijn de echte effecten bekend. Een eerste versie van het model is blind getoetst en
haalde die toets niet: het overschatte wat online in de winkel oplevert en gaf een budgetadvies dat in werkelijkheid
omzet zou kosten. Het model is daarna verbeterd (verwachtingen in ROAS, seizoen per maand, beweeglijk basisniveau). De
keuzes daarvoor zijn gemaakt op grond van controles die geen kennis van de echte effecten vragen. Maar wie de uitkomst
van een toets kent, kiest nooit helemaal blind. De tweede toets in bijlage F is daarom <b>niet meer volledig blind</b>.</p>
"""
    hoofdstuk("h10", "10", "Beperkingen", inhoud_, voorwie("mkt", "an"))


def h_kanalen() -> None:
    delen = []
    for c in KAN:
        k = K[c]
        if c == "email_sends":
            regels = [["Verzonden mails per jaar", _nl(k["besteding_per_jaar"], 0)],
                      ["Extra omzet per jaar (winkel + online)", f"{mln(k['bijdrage_totaal_per_jaar']['med'], 2)} <span class='iv-in'>({iv(k['bijdrage_totaal_per_jaar'], mlnk, d=2)})</span>"],
                      ["Deel in de winkel", f"{pct(k['aandeel_winkel']['med'])} <span class='iv-in'>({iv(k['aandeel_winkel'], pct)})</span>"],
                      ["Halfwaardetijd", f"{dec(k['halfwaarde_weken']['med'], 1)} weken"]]
        else:
            regels = [["Besteding per jaar (gemiddeld; laatste 52 weken)", f"{mln(k['besteding_per_jaar'], 2)}; {mln(k['besteding_laatste_jaar'], 2)}"],
                      ["Extra omzet per jaar (winkel + online)", f"{mln(k['bijdrage_totaal_per_jaar']['med'], 2)} <span class='iv-in'>({iv(k['bijdrage_totaal_per_jaar'], mlnk, d=2)})</span>"],
                      ["ROAS winkel · online · totaal", f"{dec(k['roas_winkel']['med'])} · {dec(k['roas_online']['med'])} · <b>{dec(k['roas_totaal']['med'])}</b> <span class='iv-in'>(totaal {iv(k['roas_totaal'])})</span>"],
                      ["Deel in de winkel", f"{pct(k['aandeel_winkel']['med'])} <span class='iv-in'>({iv(k['aandeel_winkel'], pct)})</span>"],
                      ["Marginale ROAS (volgende euro)", f"{dec(k['mroas_totaal']['med'])} <span class='iv-in'>({iv(k['mroas_totaal'])})</span>"],
                      ["Halfwaardetijd", f"{dec(k['halfwaarde_weken']['med'], 1)} weken <span class='iv-in'>({iv(k['halfwaarde_weken'], dec, d=1)})</span>"],
                      ["Zekerheid", breedte(k["roas_totaal"])]]
            if c in ADV["factor"]:
                f = ADV["factor"][c]
                regels.append(["Advies (eerste stap)", ("+" if f > 1 else "") + pct(f - 1)])
        delen.append(f"""<div class="kanaalprofiel">
<h2 id="k-{c}">{L(c)} <span class="soort">{'offline' if c in OFFL else 'online'}</span><span class="mk">@@k-{c}@@</span></h2>
<img src="figuren/kanaal_{c}.png" alt="Kanaalprofiel {esc(L(c))}">
{tabel(["", ""], regels, klasse="profiel")}
</div>""")
    inhoud_ = f"""
<p class="lead">Per kanaal: hoe het budget door de tijd liep, wat het opleverde in de winkel en online, hoe lang het
naweekt en hoe dicht het bij verzadiging zit.</p>
<p class="klein">Elke figuur heeft vijf delen:</p>
<ul class="klein">
<li><b>Boven:</b> de besteding per week.</li>
<li><b>Midden links:</b> de extra omzet per week die het kanaal opleverde, verdeeld over winkel en online.</li>
<li><b>Midden rechts:</b> de responscurve: hoeveel extra omzet per week (winkel + online) het kanaal oplevert bij elk
weekbudget, met de 90%-band. De stip is het huidige gemiddelde weekbudget.</li>
<li><b>Onder links: het naijleffect</b> (adstock): welk deel van het totale effect van een reclameweek in die week zelf
valt (week 0) en welk deel in de weken erna. De halfwaardetijd in de titel is het aantal weken waarna de helft van het
effect binnen is. De zwarte streepjes geven de 90%-band. Een kort naijleffect (search, Meta) betekent dat je snel
resultaat ziet. Een lang naijleffect (tv) betekent dat een campagne nog weken doorwerkt, en dat je het effect onderschat
als je alleen naar de campagneweken kijkt.</li>
<li><b>Onder rechts: de verzadiging</b>: wat de <i>volgende</i> euro oplevert bij elk weekbudget (de helling van de
responscurve). Hoe hoger het budget, hoe minder de volgende euro oplevert. Ligt de stip boven de stippellijn van € 1,
dan levert extra budget nog meer omzet op dan het kost. Ligt hij eronder, dan zit het kanaal dicht bij verzadiging.
Let op: dit gaat over omzet, niet over marge.</li>
</ul>
{''.join(delen)}
"""
    hoofdstuk("h11", "11", "Kanaalprofielen", inhoud_, voorwie("mkt", "an"), subs=[])


# ------------------------------------------------------------------------------------------
# bijlagen
# ------------------------------------------------------------------------------------------
def lees_priorcontrole(run_id: str) -> dict:
    p = ROOT / "mmm-workspace" / "priors" / f"{run_id}_roas_prior.md"
    uit = {}
    if p.exists():
        for m in re.finditer(r"^\| (\w+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|$", p.read_text(), re.M):
            uit[m.group(1)] = {"med": float(m.group(2)), "p05": float(m.group(3)), "p95": float(m.group(4))}
    return uit


def b_techniek() -> None:
    l_max = A["l_max"]
    inhoud_ = f"""
<p class="lead">De technische opbouw van beide modellen, voor analisten die het willen narekenen of opnieuw willen bouwen.</p>
{h2("ba-formule", "Modelvergelijking")}
<div class="kader grijs formule">
<p>y<sub>t</sub> / s<sub>y</sub> = μ<sub>t</sub> + Σ<sub>m</sub> γ<sub>m</sub>·maand<sub>m,t</sub> + Σ<sub>k</sub> (a<sub>k</sub> sin + b<sub>k</sub> cos)(2πkt/52) + Σ<sub>c</sub> γ<sub>c</sub>·z<sub>c,t</sub> + Σ<sub>j</sub> β<sub>j</sub>·tanh(λ<sub>j</sub>·A<sub>j,t</sub> / 2) + ε<sub>t</sub></p>
<p>A<sub>j,t</sub> = Σ<sub>l=0..{l_max - 1}</sub> α<sub>j</sub><sup>l</sup> x<sub>j,t−l</sub> / (s<sub>j</sub> Σ<sub>l</sub> α<sub>j</sub><sup>l</sup>) &nbsp;&nbsp;(genormaliseerd geometrisch naijleffect)</p>
<p>μ<sub>t</sub> = μ<sub>0</sub> · exp(f(t)), f ~ benaderd Gaussisch proces (HSGP, 40 basisfuncties, lengteschaal rond 52 weken)</p>
<p>ε<sub>t</sub> ~ Student-t(ν = 5, σ)</p>
</div>
{tabel(["Onderdeel", "Keuze", "Toelichting"], [
    ["Software", "pymc-marketing 1.5.0, PyMC 6.4.0, ArviZ 1.3.0, Python 3.12", "Vaste versies (requirements-lock.txt)"],
    ["Doel", "omzet_winkel (hoofdmodel) en omzet_online", "Twee afzonderlijke modellen met dezelfde opbouw"],
    ["Schaal", "doel gedeeld door het maximum (s<sub>y</sub>); elk kanaal gedeeld door zijn maximum (s<sub>j</sub>)", "Standaard in pymc-marketing"],
    ["Naijleffect", f"geometrisch, genormaliseerd, maximaal {l_max} weken", "α per kanaal"],
    ["Verzadiging", "logistisch: β·tanh(λx/2)", "λ bepaalt hoe snel het kanaal verzadigt"],
    ["Basisniveau", "tijdsafhankelijk intercept (HSGP)", "Rustig meebewegend; vangt groei en merkkracht"],
    ["Seizoen", "11 maandvariabelen (januari = referentie) + 1 jaargolf (Fourier)", "Scherpe maandpieken en een vloeiende restvorm"],
    ["Overige invloeden", "12 variabelen (gestandaardiseerd of 0/1)", "Zie bijlage D"],
    ["Ruis", "Student-t met 5 vrijheidsgraden", "Robuust voor uitschieters zoals Black Friday"],
    ["IJkpunt", "Meta-proef (april–mei 2025) als liftmeting", "x = besteding per week tijdens de proef, Δx = ingehouden besteding per week"],
    ["Rekenwerk", "NUTS, 4 ketens × 2.000 trekkingen na 2.000 opwarmstappen, target_accept 0,95", "Vast startgetal (random seed) voor reproduceerbaarheid"],
], klasse="smal")}
{h2("ba-roas", "Hoe ROAS en bijdrage zijn berekend")}
<p>De bijdrage van een kanaal per week is β·tanh(λA/2)·s<sub>y</sub>, per trekking uit de posterior. De ROAS is de som
van de bijdrage over alle weken gedeeld door de som van de besteding. Winkel en online komen uit hun eigen model; de
totale ROAS is per trekking de som van beide (trekkingen zijn onafhankelijk gecombineerd). Het deel in de winkel is
bijdrage winkel / (winkel + online). Marginale ROAS: de extra bijdrage bij 1% meer besteding in de laatste 52 weken,
gedeeld door die 1%. Halfwaardetijd: ln(0,5)/ln(α).</p>
<p>De scripts staan in de repository: <code>scripts/voorbereiding_swiss_sense.py</code> (data),
<code>scripts/fit_swiss_sense.py</code> (model), <code>scripts/analyse_swiss_sense.py</code> (uitkomsten en budget),
<code>scripts/grafieken_swiss_sense.py</code> en <code>scripts/rapport_swiss_sense.py</code>.</p>
"""
    hoofdstuk("ba", "A", "Bijlage A · Technische specificatie", inhoud_, voorwie("an"))


def b_diagnostiek() -> None:
    def rij(d: dict, f: dict) -> list[list[str]]:
        return [
            ["Divergenties", "Is het rekenwerk ergens uit de bocht gevlogen?", str(d["divergenties"]), "0", status(d["divergenties"] == 0)],
            ["R-hat (max.)", "Komen de 4 losse rekenrondes op hetzelfde uit?", dec(d["max_rhat"], 3), "≤ 1,01", status(d["max_rhat"] <= 1.01)],
            ["ESS bulk (min.)", "Genoeg bruikbare trekkingen voor het midden van de verdeling?", _nl(d["min_ess_bulk"], 0), "≥ 400", status(d["min_ess_bulk"] >= 400)],
            ["ESS staart (min.)", "Genoeg bruikbare trekkingen voor de randen van de intervallen?", _nl(d["min_ess_tail"], 0), "≥ 400", status(d["min_ess_tail"] >= 400)],
            ["MCSE bijdrage", "Hoe nauwkeurig is de bijdrage per kanaal door het rekenwerk zelf (als deel van de spreiding)?", dec(d["max_mcse_t_sd_bijdrage"], 3), "≤ 0,10", status(d["max_mcse_t_sd_bijdrage"] <= 0.1)],
            ["BFMI (min.)", "Verkent het rekenwerk de hele verdeling goed?", dec(min(d["bfmi"]), 2) if d.get("bfmi") else "n.v.t.", "≥ 0,2", status(not d.get("bfmi") or min(d["bfmi"]) >= 0.2)],
            ["R²", "Welk deel van de schommelingen verklaart het model?", dec(f["r2"]), "hoger is beter", ""],
            ["MAPE", "Gemiddelde afwijking per week", pct(f["mape"], 1), "lager is beter", ""],
            ["Dekking 90%-band", "Deel van de weken binnen de 90%-band", pct(f["dekking_90"]), "rond 90%", status(0.8 <= f["dekking_90"] <= 0.98)],
        ]
    kop = ["Controle (term)", "In gewone taal", "Uitkomst", "Norm", ""]
    ok = all(d["divergenties"] == 0 and d["max_rhat"] <= 1.01 and d["min_ess_bulk"] >= 400 for d in (DW, DO))
    inhoud_ = f"""
<p class="lead">{"Het rekenwerk is bij beide modellen betrouwbaar gegaan." if ok else "Het rekenwerk is niet bij beide modellen betrouwbaar gegaan; zie de tabellen."}
De vier losse rekenrondes komen op hetzelfde uit, het rekenwerk is nergens ontspoord en er zijn ruim genoeg
bruikbare trekkingen om de intervallen nauwkeurig te bepalen.</p>
{h2("bb-winkel", "Winkelmodel")}
{tabel(kop, rij(DW, FW), {2}, "smal")}
{h2("bb-online", "Online model")}
{tabel(kop, rij(DO, FO), {2}, "smal")}
{h2("bb-plausibel", "Aannemelijkheid van de uitkomsten")}
<p>Naast het rekenwerk is gecontroleerd of de uitkomsten aannemelijk zijn: het basisniveau is in geen enkele week
negatief, het deel van de omzet door media ligt bij de winkel op {pct(OMZ['media_aandeel_winkel']['med'])} en online op
{pct(OMZ['media_aandeel_online']['med'])} (norm: onder ongeveer 60% voor een gevestigd merk), en geen enkel kanaal
neemt meer dan de helft van het media-effect voor zijn rekening.</p>
<p>De vaste controle meldt één aandachtspunt: bij de parameters voor naijleffect, verzadiging en sterkte is de spreiding
na het schatten nauwelijks kleiner dan vooraf. De data alleen bepalen die drie dus niet scherp, ieder afzonderlijk.
Hun combinatie, de ROAS, wordt wél door de data bijgesteld (bijlage C). Dit is gebruikelijk bij een MMM met veel
kanalen en is de reden dat de verwachtingen vooraf zorgvuldig in ROAS-termen zijn gekozen.</p>
<p class="klein">Volledige rapporten: <code>mmm-workspace/runs/{A['runs']['winkel']}/diagnostics_report.md</code> en
<code>mmm-workspace/runs/{A['runs']['online']}/diagnostics_report.md</code>. Uitleg van de termen: bijlage G.</p>
"""
    hoofdstuk("bb", "B", "Bijlage B · Controle van het rekenwerk", inhoud_, voorwie("an"))


def b_priors() -> None:
    pw, po = lees_priorcontrole(A["runs"]["winkel"]), lees_priorcontrole(A["runs"]["online"])
    rijen = []
    for c in BETAALD:
        k = K[c]
        p1, p2 = pw.get(c), po.get(c)
        rijen.append([L(c),
                      f"{dec(p1['med'])} <span class='iv-in'>({dec(p1['p05'])} – {dec(p1['p95'])})</span>" if p1 else "–",
                      roas_tekst(k["roas_winkel"]),
                      f"{dec(p2['med'])} <span class='iv-in'>({dec(p2['p05'])} – {dec(p2['p95'])})</span>" if p2 else "–",
                      roas_tekst(k["roas_online"])])
    pk = A["priors"]["kanaal"]
    rij2 = [[L(c), dec(pk[c]["alpha_prior_gem"]), med_iv(pk[c]["alpha_post"]),
             dec(pk[c]["lam_prior_gem"]), med_iv(pk[c]["lam_post"])] for c in KAN if c in pk]
    rp = A["roas_prior"]
    strak = (rp["online"] or {}).get("strak") or {}
    inhoud_ = f"""
<p class="lead">Wat verwachtten we vooraf, en wat hebben de data daaraan veranderd? Waar de uitkomst ver van de verwachting
ligt, hebben de data het model iets geleerd. Waar ze dicht bij elkaar liggen, zeggen de data weinig over dat kanaal.</p>
{h2("bc-roas", "ROAS: verwachting vooraf en uitkomst")}
<p>Verwachting vooraf: ROAS-mediaan {dec(rp['winkel']['mediaan'], 1)} (winkel) en {dec(rp['online']['mediaan'], 1)} (online), met
een LogNormaal-breedte van {dec(rp['winkel']['sigma'], 1)}.{(" In het online model is de breedte voor " + ", ".join(L(c) for c in strak) + " verkleind tot " + dec(list(strak.values())[0], 1) + ", omdat het budget van die kanalen de vraag volgt (zie hoofdstuk 6).") if strak else ""}
De tabel geeft de verwachting vooraf zoals die volgt uit alle drie de priors samen (2.000 trekkingen), en de uitkomst.</p>
{tabel(["Kanaal", "Winkel vooraf", "Winkel uitkomst", "Online vooraf", "Online uitkomst"], rijen, {1, 2, 3, 4}, "smal")}
{h2("bc-param", "Naijleffect en verzadiging (winkelmodel)")}
<p>α: deel van het effect dat elke week doorwerkt naar de volgende week (0 = geen naijleffect). λ: hoe snel het kanaal
verzadigt (hoger = sneller). Verwachting vooraf is het gemiddelde van de prior uit de catalogus per kanaaltype.</p>
{tabel(["Kanaal", "α vooraf", "α uitkomst (90%)", "λ vooraf", "λ uitkomst (90%)"], rij2, {1, 2, 3, 4}, "smal")}
"""
    hoofdstuk("bc", "C", "Bijlage C · Verwachtingen vooraf en uitkomsten", inhoud_, voorwie("an"))


def b_controls() -> None:
    lab = {"korting_basis_pct_z": "Korting (basis)", "extra_korting_pct_z": "Extra actiekorting",
           "black_friday_week": "Black Friday-week", "winkels_nl_z": "Aantal winkels",
           "consumentenvertrouwen_grote_aankopen_z": "Consumentenvertrouwen", "prijsindex_woninginrichting_z": "Prijsindex",
           "temperatuur_gem_z": "Temperatuur", "feestdag_week": "Feestdag in de week",
           "schoolvakantie_aandeel": "Schoolvakantie", "salarisweek": "Salarisweek", "trend_z": "Trend",
           "concurrent_mediadruk_z": "Mediadruk concurrenten"}
    cw, co = A["controls"]["winkel"], A["controls"]["online"]
    rijen = [[lab.get(c, c), med_iv(cw[c], eur), med_iv(co[c], eur) if c in co else "–"] for c in cw]
    mn = A.get("maandniveau", {})
    maanden = ["feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]
    mrij = []
    for m in maanden:
        w, o = mn.get("winkel", {}).get(m), mn.get("online", {}).get(m)
        mrij.append([m, med_iv(w, eur) if w else "–", med_iv(o, eur) if o else "–"])
    inhoud_ = f"""
<p class="lead">De invloeden buiten media om, in euro's omzet per week. Voor 0/1-variabelen (Black Friday, feestdag,
salarisweek) is het effect in een week waarin het speelt; voor gestandaardiseerde variabelen het effect van één
standaardafwijking hoger dan gemiddeld; voor schoolvakantie het effect van een volledige vakantieweek.</p>
{h2("bd-controls", "Overige invloeden")}
{tabel(["Invloed", "Winkel per week (90%-interval)", "Online per week (90%-interval)"], rijen, {1, 2}, "smal")}
{h2("bd-maand", "Seizoen per maand")}
<p>Extra omzet per week ten opzichte van januari (de referentiemaand), los van de vloeiende jaargolf.</p>
{tabel(["Maand", "Winkel per week", "Online per week"], mrij, {1, 2}, "smal")}
"""
    hoofdstuk("bd", "D", "Bijlage D · Overige invloeden en seizoen", inhoud_, voorwie("an"))


def b_cv() -> None:
    cv = A.get("cv")
    if not cv:
        inhoud_ = "<p>De cross-validatie is niet uitgevoerd.</p>"
    else:
        rijen = [[str(f["fold"]), f"{f['train_periods']} weken (tot {f['train_end'][:10]})",
                  f"{f['test_start'][:10]} – {f['test_end'][:10]}",
                  dec(f["r2_train"]) if f.get("r2_train") is not None else "–",
                  dec(f["r2_holdout"]) if f.get("r2_holdout") is not None else "–",
                  pct(f["mape_holdout"], 1) if f.get("mape_holdout") is not None else "–"] for f in cv["folds"]]
        inhoud_ = f"""
<p class="lead">Het winkelmodel is drie keer opnieuw geschat op een kortere periode en heeft daarna telkens de volgende
13 weken voorspeld, zonder die weken te kennen. Dit heet time-slice cross-validatie.</p>
{tabel(["Ronde", "Geschat op", "Voorspeld", "R² geschat", "R² voorspeld", "Afwijking voorspeld"], rijen, {3, 4, 5}, "smal")}
<p>Gemiddeld: R² op de voorspelde weken {dec(cv['r2_cv'])}, afwijking {pct(cv['mape_cv'], 1)} per week. Het verschil met de
geschatte weken (R² {dec(cv['r2_train_mean'])}) is {dec(cv['overfit_gap'])}; de norm is maximaal 0,20.
{"Dat valt binnen de norm." if cv['overfit_gap'] <= 0.2 else "Dat is meer dan de norm."} {rondes_tekst(cv)}</p>
<p class="klein">Elke ronde gebruikt dezelfde opbouw en verwachtingen vooraf als het eindmodel, met 1.000 trekkingen per
keten. Een R² op 13 weken is gevoelig voor de spreiding in juist die weken; de gemiddelde afwijking is daarom de
stabielere maat. Volledig rapport: <code>mmm-workspace/cv/{cv['cv_id']}/cv_report.md</code>.</p>
"""
    hoofdstuk("be", "E", "Bijlage E · Cross-validatie", inhoud_, voorwie("an"))


def b_blind() -> None:
    if not B:
        hoofdstuk("bf", "F", "Bijlage F · Blinde toets", "<p>Niet uitgevoerd.</p>", voorwie("an"))
        return
    rij = []
    raak = 0
    for c in BETAALD:
        e = B["kanalen"].get(c)
        if not e:
            continue
        q = K[c]["roas_totaal"]
        binnen = q["p05"] <= e["totaal"] <= q["p95"]
        raak += binnen
        rij.append([L(c), dec(e["totaal"]), roas_tekst(q), status(binnen, "binnen", "buiten")])
    g = B["groepen"]["online"]
    gr = [["Winkelomzet per jaar door online kanalen", mln(g["winkel"]), med_iv(G_ON["winkel"], mlnk)],
          ["Deel van het online effect in de winkel", pct(g["aandeel_winkel"]), med_iv(G_ON["aandeel_winkel"], pct)],
          ["ROAS online kanalen, winkel + online", dec(g["roas_totaal_excl_email"]), med_iv(G_ON["roas_totaal_excl_email"])],
          ["Deel winkelomzet door media", pct(B["media_aandeel_winkel"]), med_iv(OMZ["media_aandeel_winkel"], pct)],
          ["Deel online omzet door media", pct(B["media_aandeel_online"]), med_iv(OMZ["media_aandeel_online"], pct)]]
    for r, e, q in zip(gr, [g["winkel"], g["aandeel_winkel"], g["roas_totaal_excl_email"], B["media_aandeel_winkel"],
                            B["media_aandeel_online"]],
                       [G_ON["winkel"], G_ON["aandeel_winkel"], G_ON["roas_totaal_excl_email"],
                        OMZ["media_aandeel_winkel"], OMZ["media_aandeel_online"]]):
        r.append(status(q["p05"] <= e <= q["p95"], "binnen", "buiten"))
    br = []
    for s in B["budget"]["scenarios"]:
        if s["budgetfactor"] != 1.0:
            continue
        br.append(["±" + pct(s["vangrail"]) if s["vangrail"] else "vrij (0–2×)",
                   f"{mln(s['model_med'], 2)} <span class='iv-in'>({mlnk(s['model_p05'], 2)} – {mlnk(s['model_p95'], 2)})</span>",
                   mln(s["echt"], 2), status(s["echt"] > 0, "levert op", "kost omzet")])
    inhoud_ = f"""
<p class="lead">Omdat de data synthetisch zijn, kennen we de echte effecten. Daarmee kunnen we iets wat met echte data
niet kan: controleren of het model de waarheid terugvindt. Van de {len(rij)} kanalen ligt de echte ROAS bij {raak}
binnen het 90%-interval van het model.</p>
<div class="kader rand"><b>Niet volledig blind.</b> Een eerste versie van het model haalde deze toets niet. Bij het
verbeteren zijn alleen controles gebruikt die geen kennis van de echte effecten vragen. Toch is de toets hieronder niet
meer volledig blind, omdat de uitkomst van de eerste toets bekend was. Bij een eerlijk model verwacht je dat ongeveer 9
van de 10 echte waarden binnen het 90%-interval liggen.</div>
{h2("bf-kanaal", "ROAS per kanaal: echt tegenover model")}
{tabel(["Kanaal", "Echte ROAS", "Model (90%-interval)", "Echt binnen interval?"], rij, {1, 2}, "smal")}
{h2("bf-groep", "De hoofdvraag: online in de winkel")}
{tabel(["Maat", "Echt", "Model (90%-interval)", "Echt binnen interval?"], gr, {1, 2}, "smal")}
{h2("bf-budget", "Zou het budgetadvies echt werken?")}
<p>We hebben de herverdelingen uit hoofdstuk 9 doorgerekend met de échte responscurven. Zo zien we of het advies in
werkelijkheid omzet had opgeleverd.</p>
{tabel(["Ruimte per kanaal (gelijk budget)", "Model: extra omzet per jaar", "Echt: extra omzet per jaar", "Oordeel"], br, {1, 2}, "smal")}
<p class="klein">De echte waarden komen uit <code>data/demo/swiss_sense_waarheid.md</code>; de berekening staat in
<code>scripts/blinde_toets_swiss_sense.py</code>.</p>
"""
    hoofdstuk("bf", "F", "Bijlage F · Blinde toets: model tegenover de waarheid", inhoud_, voorwie("an"))


def b_begrippen() -> None:
    termen = [
        ("Media Mix Model (MMM)", "Rekenmodel dat de omzet per week opsplitst in een basis en een bijdrage per mediakanaal."),
        ("Basis", "Omzet die er zonder reclame ook was geweest: merk, seizoen, winkels, acties."),
        ("Bijdrage", "Extra omzet die het model aan een kanaal toeschrijft."),
        ("ROAS", "Return on ad spend: extra omzet per euro mediabudget. Omzet, geen winst."),
        ("Marginale ROAS", "Wat de volgende euro in een kanaal oplevert bij het huidige budget."),
        ("Naijleffect (adstock)", "Reclame werkt na: het effect van deze week loopt door in de weken erna."),
        ("Halfwaardetijd", "Aantal weken waarna de helft van het effect van een euro is uitgewerkt."),
        ("Verzadiging (saturation)", "Hoe meer je uitgeeft, hoe minder elke extra euro oplevert."),
        ("Responscurve", "Grafiek van extra omzet tegen besteding; laat de verzadiging zien."),
        ("Bayesiaans model", "Model dat verwachtingen vooraf combineert met de data en bij elke uitkomst de onzekerheid geeft."),
        ("Prior (verwachting vooraf)", "Wat we vóór het zien van de data redelijk vinden, met een marge."),
        ("Posterior", "Wat het model na het zien van de data concludeert."),
        ("90%-interval", "We zijn 90% zeker dat de echte waarde daartussen ligt."),
        ("Mediaan", "De middelste schatting: de helft van de mogelijke uitkomsten ligt hoger, de helft lager."),
        ("R²", "Welk deel van de schommelingen in de omzet het model verklaart (1 = alles)."),
        ("MAPE", "Gemiddelde afwijking per week, in procenten van de omzet."),
        ("Divergentie", "Plek waar het rekenwerk uit de bocht vloog; moet 0 zijn."),
        ("R-hat", "Controle of de 4 losse rekenrondes op hetzelfde uitkomen; norm ≤ 1,01."),
        ("ESS", "Effective sample size: aantal bruikbare trekkingen; norm ≥ 400."),
        ("MCSE", "Onnauwkeurigheid die door het rekenwerk zelf ontstaat."),
        ("BFMI", "Controle of het rekenwerk de hele verdeling goed verkent; norm ≥ 0,2."),
        ("Cross-validatie", "Model schatten op een deel van de weken en de volgende weken laten voorspellen."),
        ("Liftmeting / proef", "Experiment waarbij een kanaal in een deel van de regio's uitstaat, om het effect direct te meten."),
        ("Mediator", "Tussenstap waarlangs reclame werkt, zoals websitebezoek. Hoort niet als verklarende variabele in het model."),
        ("Platform-ROAS", "Opbrengst die Google of Meta zelf rapporteert, op basis van online aankopen na een klik of vertoning."),
        ("HSGP", "Rekentechniek voor een rustig meebewegend basisniveau."),
        ("Fourier", "Vloeiende golf om een seizoenspatroon te beschrijven."),
    ]
    inhoud_ = (f'<p class="lead">Alle vaktermen uit dit rapport in gewone taal. Uitgebreidere uitleg staat in '
               f'<code>docs/begrippen.md</code>.</p>'
               + tabel(["Begrip", "Betekenis"], [[f"<b>{t}</b>", u] for t, u in termen], klasse="smal"))
    hoofdstuk("bg", "G", "Bijlage G · Begrippenlijst", inhoud_, voorwie("dir", "mkt", "an"))


# ------------------------------------------------------------------------------------------
# samenstellen en drukken
# ------------------------------------------------------------------------------------------
def bouw_alles() -> None:
    HOOFDSTUKKEN.clear()
    for f in (h_samenvatting, h_introductie, h_intake, h_opzet, h_data, h_besluiten, h_resultaten,
              h_interpretatie, h_advies, h_beperkingen, h_kanalen,
              b_techniek, b_diagnostiek, b_priors, b_controls, b_cv, b_blind, b_begrippen):
        f()


def secties() -> str:
    uit = []
    for h in HOOFDSTUKKEN:
        bijlage = not h["nr"].isdigit()
        kop = "Bijlage " + h["nr"] if bijlage else "Hoofdstuk " + h["nr"]
        titel = re.sub(r"^Bijlage \w · ", "", h["titel"])
        uit.append(f'<section class="hoofdstuk vel{" bijlage" if bijlage else ""}" id="{h["id"]}">'
                   f'<div class="hnr">{kop}</div><h1 class="h">{titel}<span class="mk">@@{h["id"]}@@</span></h1>'
                   f'<div class="voor">{h["voor"]}</div>{h["inhoud"]}</section>')
    return "\n".join(uit)


def document(paginas: dict, met_omslag: bool = True, alleen_omslag: bool = False) -> str:
    kop = f"""<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8">
<title>Swiss Sense · Media Mix Model 2023–2026 (fictief voorbeeld)</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="rapport.css"></head><body>"""
    if alleen_omslag:
        return kop.replace("</head>", "<style>@page { margin: 0; }</style></head>") + omslag() + "</body></html>"
    return (kop + (omslag() if met_omslag else "") + colofon() + inhoud(paginas) + secties() + "</body></html>")


VOET = ('<div style="width:100%;font-family:Arial,sans-serif;font-size:6.8pt;color:#5F6468;padding:0 18mm;'
        'display:flex;justify-content:space-between;align-items:center">'
        '<span><b style="color:#E30414">■</b>&nbsp; Swiss Sense · Media Mix Model · ' + DISCLAIMER + '</span>'
        '<span class="pageNumber" style="font-weight:700;color:#1C2125"></span></div>')


def druk(html_pad: Path, pdf_pad: Path, omslag_: bool) -> None:
    import subprocess
    subprocess.run(["node", str(ROOT / "scripts" / "druk_pdf.js"), str(html_pad), str(pdf_pad),
                    "omslag" if omslag_ else "body", VOET], check=True, cwd=ROOT)


def paginas_uit_pdf(pdf_pad: Path) -> dict:
    from pypdf import PdfReader
    uit = {}
    for i, page in enumerate(PdfReader(str(pdf_pad)).pages, 1):
        for m in re.finditer(r"@@([\w-]+)@@", (page.extract_text() or "").replace("\n", "")):
            uit.setdefault(m.group(1), i)
    return uit


def main() -> None:
    from pypdf import PdfReader, PdfWriter
    bouw_alles()
    tmp = MAP / "_tmp"
    tmp.mkdir(exist_ok=True)
    # 1. omslag apart (geen voettekst)
    (MAP / "_omslag.html").write_text(document({}, alleen_omslag=True))
    druk(MAP / "_omslag.html", tmp / "omslag.pdf", True)
    # 2. proefdruk van de rest om paginanummers te vinden
    leeg = {h["id"]: "00" for h in HOOFDSTUKKEN} | {s: "00" for h in HOOFDSTUKKEN for s, _ in h["subs"]}
    (MAP / "_body.html").write_text(document(leeg, met_omslag=False))
    druk(MAP / "_body.html", tmp / "body.pdf", False)
    pag = paginas_uit_pdf(tmp / "body.pdf")
    mis = [k for k in leeg if k not in pag]
    if mis:
        print("let op: geen pagina gevonden voor", mis, file=sys.stderr)
    pag = {k: str(v) for k, v in pag.items()}
    # 3. definitieve druk
    (MAP / "_body.html").write_text(document(pag, met_omslag=False))
    druk(MAP / "_body.html", tmp / "body.pdf", False)
    pag2 = paginas_uit_pdf(tmp / "body.pdf")
    if {k: str(v) for k, v in pag2.items()} != pag:
        print("let op: paginanummers verschoven in de tweede druk", file=sys.stderr)
    w = PdfWriter()
    for f in ("omslag.pdf", "body.pdf"):
        for page in PdfReader(str(tmp / f)).pages:
            w.add_page(page)
    w.add_metadata({"/Title": "Swiss Sense · Media Mix Model 2023–2026 (fictief voorbeeld)",
                    "/Subject": DISCLAIMER})
    with open(MAP / "rapport.pdf", "wb") as fh:
        w.write(fh)
    (MAP / "rapport.html").write_text(document(pag))
    for f in ("_omslag.html", "_body.html"):
        (MAP / f).unlink()
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    print("klaar:", MAP / "rapport.pdf", len(PdfReader(str(MAP / "rapport.pdf")).pages), "pagina's")


if __name__ == "__main__":
    main()
