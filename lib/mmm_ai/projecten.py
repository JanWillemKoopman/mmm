"""One MMM project per client, locally and in Supabase.

Locally every project lives in ``mmm-projecten/<slug>/``. ``mmm-workspace`` is a symlink to
the active project, so every command that reads or writes ``mmm-workspace/`` keeps working.

Supabase is optional. When /mmm-setup connected one (``mmm-instellingen.json``), the
``mmm_*`` tables (``sql/mmm_schema.sql``) hold a small summary per project: the client, the
progress per step, the spec, and per run the fit, diagnostics and the channel results. Raw
data and model files (``model.nc``) are not stored. This module only builds the SQL; Claude
runs it through the Supabase connector, so no key is needed here.

CLI::

    python3 -I lib/mmm_ai/projecten.py lijst [--json]
    python3 -I lib/mmm_ai/projecten.py nieuw --klant "Naam" [--soort fictief|demo|echt] [--omschrijving TEXT]
    python3 -I lib/mmm_ai/projecten.py open SLUG
    python3 -I lib/mmm_ai/projecten.py migreer --klant "Naam" [--soort ...]   # bestaande mmm-workspace/ omzetten
    python3 -I lib/mmm_ai/projecten.py sql-opslaan [--kort]                  # SQL voor Supabase (actief project)
    python3 -I lib/mmm_ai/projecten.py herstel BUNDEL.json                    # project terugzetten uit Supabase
    python3 -I lib/mmm_ai/projecten.py instellingen [--supabase-project ID | --zonder-supabase] [--setup-klaar] [--modal]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shutil
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mmm_ai.project_scan import LAATSTE_STAP, SIMPEL, STAGES  # noqa: E402

PROJECTEN = "mmm-projecten"
WORKSPACE = "mmm-workspace"
META = "project.json"
INSTELLINGEN = "mmm-instellingen.json"  # per user, git-ignored; written by /mmm-setup
SOORTEN = ("fictief", "demo", "echt")
# Supabase SQL: functions created by sql/mmm_schema.sql.
SQL_OVERZICHT = "select * from mmm_overzicht();"
# Gate status in progress.json (project_scan) <-> mmm_stappen.status in Supabase.
STATUS_NAAR_DB = {"passed": "akkoord", "skipped": "overgeslagen", "blocked": "geblokkeerd"}
STATUS_UIT_DB = {v: k for k, v in STATUS_NAAR_DB.items()}


def _nu() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def slug(naam: str) -> str:
    s = unicodedata.normalize("NFKD", naam).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(.*?\)", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if not s:
        raise ValueError(f"geen bruikbare naam: {naam!r}")
    return s[:60]


def projecten_root(base: Path) -> Path:
    return base / PROJECTEN


def actief(base: Path) -> str | None:
    """Slug of the active project, or None (no symlink, or a plain legacy folder)."""
    ws = base / WORKSPACE
    if ws.is_symlink():
        return Path(os.readlink(ws)).name
    return None


def legacy_workspace(base: Path) -> bool:
    ws = base / WORKSPACE
    return ws.is_dir() and not ws.is_symlink()


def _lees_meta(d: Path) -> dict:
    p = d / META
    meta = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    meta.setdefault("slug", d.name)
    meta.setdefault("klant", d.name)
    meta.setdefault("soort_data", "onbekend")
    return meta


def _stages(d: Path) -> dict:
    """Gate decisions of one project folder (same file project_scan writes)."""
    p = d / "progress.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except (OSError, ValueError):
        data = {}
    st = data.get("stages")
    return st if isinstance(st, dict) else {}


def _voortgang(d: Path) -> dict:
    stages = _stages(d)
    klaar = sorted(int(k) for k, v in stages.items() if v.get("status") in ("passed", "skipped"))
    volgende = next((s.num for s in STAGES if str(s.num) not in stages
                     or stages[str(s.num)].get("status") not in ("passed", "skipped")), None)
    return {
        "stappen_klaar": len(klaar),
        "volgende_stap": volgende,
        "volgende_stap_naam": SIMPEL.get(volgende, "alle stappen klaar") if volgende is not None else "alle stappen klaar",
        "laatst_bijgewerkt": max((v.get("recorded_at", "") for v in stages.values()), default=""),
    }


def lijst(base: Path) -> list[dict]:
    root = projecten_root(base)
    uit = []
    act = actief(base)
    if root.is_dir():
        for d in sorted(p for p in root.iterdir() if p.is_dir()):
            meta = _lees_meta(d)
            uit.append({**meta, **_voortgang(d), "actief": d.name == act, "map": str(d.relative_to(base))})
    return uit


def _wijs_naar(base: Path, s: str) -> None:
    ws = base / WORKSPACE
    if legacy_workspace(base):
        raise SystemExit(f"{WORKSPACE}/ is nog een gewone map. Zet die eerst om met: projecten.py migreer --klant NAAM")
    if ws.is_symlink():
        ws.unlink()
    ws.symlink_to(Path(PROJECTEN) / s, target_is_directory=True)


def nieuw(base: Path, klant: str, soort: str = "fictief", omschrijving: str = "") -> dict:
    if soort not in SOORTEN:
        raise SystemExit(f"--soort moet een van {SOORTEN} zijn")
    s = slug(klant)
    d = projecten_root(base) / s
    if d.exists():
        raise SystemExit(f"Er bestaat al een project '{s}'. Open het met: projecten.py open {s}")
    d.mkdir(parents=True)
    meta = {"slug": s, "klant": klant, "soort_data": soort, "omschrijving": omschrijving, "aangemaakt_op": _nu()}
    (d / META).write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _wijs_naar(base, s)
    return meta


def open_project(base: Path, s: str) -> dict:
    d = projecten_root(base) / s
    if not d.is_dir():
        raise SystemExit(f"Geen project '{s}' in {PROJECTEN}/. Bekijk de lijst met: projecten.py lijst")
    _wijs_naar(base, s)
    return _lees_meta(d)


def migreer(base: Path, klant: str, soort: str = "fictief", omschrijving: str = "") -> dict:
    """Move a plain mmm-workspace/ folder into mmm-projecten/<slug>/ and link it."""
    if not legacy_workspace(base):
        raise SystemExit(f"Er is geen gewone {WORKSPACE}/-map om om te zetten.")
    s = slug(klant)
    d = projecten_root(base) / s
    if d.exists():
        raise SystemExit(f"{d} bestaat al.")
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(base / WORKSPACE), str(d))
    meta = {"slug": s, "klant": klant, "soort_data": soort, "omschrijving": omschrijving, "aangemaakt_op": _nu()}
    (d / META).write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _wijs_naar(base, s)
    return meta


# --------------------------------------------------------------------------- #
# Supabase bundle
# --------------------------------------------------------------------------- #
def _spec(d: Path) -> dict:
    p = d / "spec.yaml"
    if not p.exists():
        return {}
    import yaml
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def _rond(x, n: int = 4):
    """Round floats to n significant digits, recursively (keeps the Supabase payload small)."""
    if isinstance(x, float):
        return float(f"{x:.{n}g}")
    if isinstance(x, dict):
        return {k: (round(v, 2) if isinstance(v, float) else v) if k in ("besteding", "spend") else _rond(v, n)
                for k, v in x.items()}
    if isinstance(x, list):
        return [_rond(v, n) for v in x]
    return x


def _runs(d: Path) -> list[dict]:
    uit = []
    runs = d / "runs"
    if not runs.is_dir():
        return uit
    for r in sorted(p for p in runs.iterdir() if p.is_dir()):
        res_p, met_p = r / "results.json", r / "metrics.json"
        if not res_p.exists() or "_cv_fold" in r.name:
            continue  # CV folds stay local; their summary is in cv/
        res = json.loads(res_p.read_text(encoding="utf-8"))
        met = json.loads(met_p.read_text(encoding="utf-8")) if met_p.exists() else {}
        diag_p = r / "diagnostics.json"
        diag = json.loads(diag_p.read_text(encoding="utf-8")) if diag_p.exists() else res.get("diagnostics")
        oordeel = None
        if isinstance(diag, dict):
            oordeel = (diag.get("verdict") or diag.get("overall") or diag.get("status")
                       or (diag.get("summary") or {}).get("tier"))
        kanalen = []
        for ch, e in (res.get("channel_summary") or {}).items():
            roas, mroas, share = e.get("roas") or {}, e.get("mroas") or {}, e.get("share") or {}
            kanalen.append({"kanaal": ch, "besteding": e.get("spend"), "aandeel_gem": share.get("mean"),
                            "roas_gem": roas.get("mean"), "roas_p05": roas.get("p05"), "roas_p95": roas.get("p95"),
                            "mroas_gem": mroas.get("mean"), "mroas_p05": mroas.get("p05"),
                            "mroas_p95": mroas.get("p95")})
        uit.append({
            "run_id": res.get("run_id", r.name),
            "soort": "holdout" if (res.get("window") or {}).get("n_holdout") else "eindmodel",
            "framework": res.get("framework", met.get("framework", "onbekend")),
            "oordeel": oordeel,
            # Small summary only: series and response curves stay local (results.json).
            # channel_summary is rebuilt by herstel() from kanalen + bijdrage.
            "resultaten": {k: res.get(k) for k in ("target", "target_label", "kpi_kind", "window", "fit",
                                                     "diagnostics", "baseline_share", "created_at")}
                          | {"sampler_config": met.get("sampler_config"),
                             "bijdrage": {ch: e.get("contribution")
                                          for ch, e in (res.get("channel_summary") or {}).items()}},
            "diagnostiek": diag if isinstance(diag, dict) else None,
            "kanalen": kanalen,
        })
    return uit


def bundel(base: Path, kort: bool = False) -> dict:
    s = actief(base)
    if s is None:
        raise SystemExit("Geen actief project. Open er een met: projecten.py open SLUG")
    d = projecten_root(base) / s
    meta, voortgang = _lees_meta(d), _voortgang(d)
    stages = _stages(d)
    spec = _spec(d)
    b = {
        "project": {"slug": s, "klant": meta["klant"], "soort_data": meta["soort_data"],
                    "omschrijving": meta.get("omschrijving", ""), "volgende_stap": voortgang["volgende_stap"],
                    "stappen_klaar": voortgang["stappen_klaar"], "laatste_stap": LAATSTE_STAP,
                    "bron_bestand": spec.get("data_path")},
        "stappen": [{"stap": k, "status": STATUS_NAAR_DB.get(v.get("status"), v.get("status")), "notitie": v.get("note", ""),
                     "bijgewerkt_op": v.get("recorded_at") or _nu()} for k, v in sorted(stages.items(), key=lambda x: int(x[0]))],
    }
    if not kort:
        b["spec"] = spec
        b["runs"] = _runs(d)
    return _rond(b)


def sql_opslaan(b: dict) -> str:
    tekst = json.dumps(b, ensure_ascii=False, default=str, separators=(",", ":"))
    tag = "b" + secrets.token_hex(4)
    while f"${tag}$" in tekst:
        tag = "b" + secrets.token_hex(4)
    return f"select mmm_opslaan(${tag}${tekst}${tag}$::jsonb);"


def herstel(base: Path, b: dict) -> dict:
    """Recreate a project folder from a Supabase bundle (mmm_ophalen)."""
    p = b["project"]
    s = p["slug"]
    d = projecten_root(base) / s
    if d.exists():
        raise SystemExit(f"{d} bestaat al lokaal; open het met: projecten.py open {s}")
    d.mkdir(parents=True)
    meta = {"slug": s, "klant": p["klant"], "soort_data": p.get("soort_data", "onbekend"),
            "omschrijving": p.get("omschrijving") or "", "aangemaakt_op": p.get("aangemaakt_op") or _nu(),
            "hersteld_uit_supabase_op": _nu()}
    (d / META).write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if b.get("spec"):
        import yaml
        (d / "spec.yaml").write_text(yaml.safe_dump(b["spec"], sort_keys=False, allow_unicode=True), encoding="utf-8")
    stages = {str(x["stap"]): {"status": STATUS_UIT_DB.get(x["status"], x["status"]), "note": x.get("notitie") or "",
                               "recorded_at": x.get("bijgewerkt_op") or ""} for x in b.get("stappen") or []}
    (d / "progress.json").write_text(json.dumps({"stages": stages}, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")
    for r in b.get("runs") or []:
        rd = d / "runs" / r["run_id"]
        rd.mkdir(parents=True, exist_ok=True)
        res = dict(r.get("resultaten") or {})
        bijdrage = res.pop("bijdrage", None) or {}
        cs = {}
        for k in r.get("kanalen") or []:
            trio = lambda pre: {"mean": k.get(f"{pre}_gem"), "p05": k.get(f"{pre}_p05"), "p95": k.get(f"{pre}_p95")}
            cs[k["kanaal"]] = {"spend": k.get("besteding"), "contribution": bijdrage.get(k["kanaal"]),
                               "share": {"mean": k.get("aandeel_gem")}, "roas": trio("roas"), "mroas": trio("mroas")}
        res["channel_summary"] = cs
        res.update({"run_id": r["run_id"], "framework": r.get("framework"), "hersteld_uit_supabase": True})
        (rd / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
        (rd / "metrics.json").write_text(json.dumps({"run_id": r["run_id"], "framework": r.get("framework"),
                                                     "sampler_config": res.get("sampler_config"),
                                                     "hersteld_uit_supabase": True}, indent=2), encoding="utf-8")
        if r.get("diagnostiek"):
            (rd / "diagnostics.json").write_text(json.dumps(r["diagnostiek"], indent=2), encoding="utf-8")
    (d / "HERSTELD.md").write_text(
        "Dit project is teruggezet uit Supabase. Het bevat de afspraken (spec), de voortgang en de "
        "samenvattingen van de runs. De data en het modelbestand (model.nc) zitten er niet in: zet de data "
        "terug op het pad in spec.yaml (data_path) en reken het model opnieuw door voordat je een stap doet "
        "die het model nodig heeft.\n", encoding="utf-8")
    if not legacy_workspace(base):
        _wijs_naar(base, s)
    return meta


# --------------------------------------------------------------------------- #
# Per-user settings (never in git)
# --------------------------------------------------------------------------- #
def lees_instellingen(base: Path) -> dict:
    p = base / INSTELLINGEN
    try:
        data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except (OSError, ValueError):
        data = {}
    return data if isinstance(data, dict) else {}


def schrijf_instellingen(base: Path, **wijzig) -> dict:
    data = lees_instellingen(base) | wijzig
    (base / INSTELLINGEN).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return data


def supabase_project(base: Path) -> str | None:
    """The user's Supabase project id, or None when Supabase is not used."""
    return lees_instellingen(base).get("supabase_project_id") or None


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _md(rows: list[dict], base: Path) -> str:
    out = []
    if legacy_workspace(base):
        out.append(f"Let op: {WORKSPACE}/ is een gewone map (nog niet omgezet). Zet hem om met `projecten.py migreer --klant NAAM`.\n")
    if not rows:
        out.append("Geen lokale projecten.")
        return "\n".join(out) + "\n"
    out += ["| Klant | Data | Klaar | Volgende stap | Actief |", "|---|---|---|---|---|"]
    for r in rows:
        stap = f"{r['volgende_stap']} – {r['volgende_stap_naam']}" if r["volgende_stap"] is not None else "alles klaar"
        out.append(f"| {r['klant']} (`{r['slug']}`) | {r['soort_data']} | {r['stappen_klaar']} van {LAATSTE_STAP + 1} "
                   f"| {stap} | {'ja' if r['actief'] else ''} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="MMM-projecten per klant")
    ap.add_argument("--base", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("lijst"); a.add_argument("--json", action="store_true")
    for naam in ("nieuw", "migreer"):
        a = sub.add_parser(naam)
        a.add_argument("--klant", required=True)
        a.add_argument("--soort", default="fictief", choices=SOORTEN)
        a.add_argument("--omschrijving", default="")
    a = sub.add_parser("open"); a.add_argument("slug")
    a = sub.add_parser("sql-opslaan"); a.add_argument("--kort", action="store_true")
    a = sub.add_parser("herstel"); a.add_argument("bundel")
    sub.add_parser("sql-overzicht")
    a = sub.add_parser("instellingen")
    g = a.add_mutually_exclusive_group()
    g.add_argument("--supabase-project", metavar="ID")
    g.add_argument("--zonder-supabase", action="store_true")
    a.add_argument("--setup-klaar", action="store_true")
    a.add_argument("--modal", action="store_true", help="Modal is ingericht (/mmm-modal-inrichten)")
    args = ap.parse_args(argv)
    base = Path(args.base).resolve()

    if args.cmd == "lijst":
        rows = lijst(base)
        print(json.dumps(rows, indent=2, ensure_ascii=False) if args.json else _md(rows, base), end="")
    elif args.cmd == "nieuw":
        m = nieuw(base, args.klant, args.soort, args.omschrijving)
        print(f"Nieuw project '{m['slug']}' gemaakt en geopend ({PROJECTEN}/{m['slug']}).")
    elif args.cmd == "migreer":
        m = migreer(base, args.klant, args.soort, args.omschrijving)
        print(f"{WORKSPACE}/ omgezet naar {PROJECTEN}/{m['slug']} en geopend.")
    elif args.cmd == "open":
        m = open_project(base, args.slug)
        print(f"Project '{m['slug']}' ({m['klant']}) geopend.")
    elif args.cmd == "sql-opslaan":
        if not supabase_project(base):
            print("-- Supabase staat uit (zie /mmm-setup): niets op te slaan, alles staat lokaal.")
        else:
            print(f"-- Supabase-project: {supabase_project(base)}")
            print(sql_opslaan(bundel(base, kort=args.kort)))
    elif args.cmd == "sql-overzicht":
        print(SQL_OVERZICHT)
    elif args.cmd == "herstel":
        b = json.loads(Path(args.bundel).read_text(encoding="utf-8"))
        m = herstel(base, b)
        print(f"Project '{m['slug']}' teruggezet uit Supabase en geopend. Lees {PROJECTEN}/{m['slug']}/HERSTELD.md.")
    elif args.cmd == "instellingen":
        wijzig = {}
        if args.supabase_project:
            wijzig["supabase_project_id"] = args.supabase_project
        if args.zonder_supabase:
            wijzig["supabase_project_id"] = None
        if args.setup_klaar:
            wijzig["setup_klaar_op"] = _nu()
        if args.modal:
            wijzig["modal_ingericht_op"] = _nu()
        data = schrijf_instellingen(base, **wijzig) if wijzig else lees_instellingen(base)
        print(json.dumps(data, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
