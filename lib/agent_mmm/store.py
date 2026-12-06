"""Opslag in Supabase (PostgREST) voor data, runs, rapporten en voortgang.

Zonder extra pakketten: alleen de standaardbibliotheek en pandas.

Instellen (omgevingsvariabelen, nooit in de repository):
  SUPABASE_URL           bijvoorbeeld https://abcdefgh.supabase.co
  SUPABASE_SERVICE_KEY   de service-role-sleutel van je EIGEN project
  MMM_TABEL_PREFIX       voorvoegsel van de tabellen (standaard mmm_)

De tabellen maak je met supabase/mmm_tabellen.sql.tmpl (zie docs/supabase.md).
"""
from __future__ import annotations

import json
import math
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Optional

import pandas as pd

BATCH = 1000


class SupabaseFout(RuntimeError):
    """Fout met een uitleg in gewone taal."""


def _urllib_http(method: str, url: str, headers: dict, body: Optional[bytes]) -> tuple[int, bytes]:
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except urllib.error.URLError as e:
        raise SupabaseFout(f"Geen verbinding met Supabase ({e.reason}). Controleer SUPABASE_URL en je netwerk.") from e


def schoon(obj: Any) -> Any:
    """Maakt een structuur JSON-veilig: NaN en oneindig worden null."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: schoon(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [schoon(v) for v in obj]
    return obj


class Opslag:
    def __init__(self, url: Optional[str] = None, sleutel: Optional[str] = None, prefix: Optional[str] = None,
                 http: Optional[Callable] = None):
        self.url = (url or os.environ.get("SUPABASE_URL", "")).rstrip("/")
        self.sleutel = sleutel or os.environ.get("SUPABASE_SERVICE_KEY", "")
        self.prefix = prefix if prefix is not None else os.environ.get("MMM_TABEL_PREFIX", "mmm_")
        if not self.url or not self.sleutel:
            raise SupabaseFout(
                "SUPABASE_URL en SUPABASE_SERVICE_KEY zijn niet ingesteld. Zet ze in de omgevingsinstellingen van je "
                "Claude Code-omgeving (niet in de repository). Stappen: docs/supabase.md."
            )
        self._http = http or _urllib_http

    # ---------- laag 1: PostgREST ----------
    def _verzoek(self, methode: str, tabel: str, params: Optional[dict] = None, body: Any = None,
                 prefer: Optional[str] = None) -> Any:
        url = f"{self.url}/rest/v1/{self.prefix}{tabel}"
        if params:
            url += "?" + urllib.parse.urlencode(params, safe=",.()*:", quote_via=urllib.parse.quote)
        headers = {"apikey": self.sleutel, "Authorization": f"Bearer {self.sleutel}", "Content-Type": "application/json"}
        if prefer:
            headers["Prefer"] = prefer
        data = json.dumps(schoon(body), allow_nan=False).encode() if body is not None else None
        status, antwoord = self._http(methode, url, headers, data)
        if status >= 400:
            raise SupabaseFout(self._uitleg(status, tabel, antwoord))
        return json.loads(antwoord) if antwoord else None

    def _uitleg(self, status: int, tabel: str, antwoord: bytes) -> str:
        tekst = antwoord.decode("utf-8", "replace")[:300]
        if status in (401, 403):
            return (f"Supabase weigert de toegang ({status}). Gebruik de service-role-sleutel van je eigen project in "
                    f"SUPABASE_SERVICE_KEY, niet de anon-sleutel. Details: {tekst}")
        if status == 404 or "PGRST205" in tekst or "does not exist" in tekst:
            return (f"De tabel {self.prefix}{tabel} bestaat niet. Maak de tabellen eerst aan met "
                    f"scripts/supabase_sql.py --prefix {self.prefix} (zie docs/supabase.md). Details: {tekst}")
        return f"Supabase gaf fout {status} bij {self.prefix}{tabel}: {tekst}"

    def invoegen(self, tabel: str, rijen: list[dict], conflict: Optional[str] = None, terug: bool = False) -> list[dict]:
        uit: list[dict] = []
        for i in range(0, len(rijen), BATCH):
            deel = rijen[i:i + BATCH]
            prefer = ("resolution=merge-duplicates," if conflict else "") + ("return=representation" if terug else "return=minimal")
            r = self._verzoek("POST", tabel, {"on_conflict": conflict} if conflict else None, deel, prefer)
            if terug and r:
                uit.extend(r)
        return uit

    def lezen(self, tabel: str, filters: Optional[dict] = None, kolommen: str = "*", sorteer: Optional[str] = None) -> list[dict]:
        uit: list[dict] = []
        offset = 0
        while True:
            params = {"select": kolommen, "limit": BATCH, "offset": offset, **(filters or {})}
            if sorteer:
                params["order"] = sorteer
            deel = self._verzoek("GET", tabel, params) or []
            uit.extend(deel)
            if len(deel) < BATCH:
                return uit
            offset += BATCH

    def verwijderen(self, tabel: str, filters: dict) -> None:
        if not filters:
            raise SupabaseFout("Verwijderen zonder filter is niet toegestaan.")
        self._verzoek("DELETE", tabel, filters, prefer="return=minimal")

    # ---------- laag 2: data ----------
    def controleer(self) -> str:
        n = len(self.lezen("datasets", kolommen="id"))
        return f"Verbinding werkt. Tabellen {self.prefix}* gevonden; {n} dataset(s)."

    def upload_dataset(self, df: pd.DataFrame, naam: str, bedrijf: Optional[str] = None, datumkolom: str = "date",
                       granulariteit: str = "weekly", bron_bestand: Optional[str] = None,
                       bewerkingen: Optional[str] = None) -> tuple[str, list[str]]:
        """Slaat een brede tabel (een rij per periode) op in lang formaat. Geeft (dataset_id, overgeslagen kolommen)."""
        if datumkolom not in df.columns:
            raise SupabaseFout(f"Kolom '{datumkolom}' (de datum) staat niet in de data. Kolommen: {', '.join(map(str, df.columns))}.")
        perioden = pd.to_datetime(df[datumkolom], errors="coerce")
        if perioden.isna().any():
            raise SupabaseFout(f"{int(perioden.isna().sum())} rij(en) hebben geen leesbare datum in kolom '{datumkolom}'.")
        dataset = self.invoegen("datasets", [{"naam": naam, "bedrijf": bedrijf, "granulariteit": granulariteit,
                                              "bron_bestand": bron_bestand, "bewerkingen": bewerkingen}], terug=True)[0]
        dataset_id = dataset["id"]
        overgeslagen, rijen = [], []
        for kolom in df.columns:
            if kolom == datumkolom:
                continue
            waarden = pd.to_numeric(df[kolom], errors="coerce")
            if waarden.notna().sum() == 0:
                overgeslagen.append(str(kolom))
                continue
            for p, w in zip(perioden, waarden):
                rijen.append({"dataset_id": dataset_id, "periode": p.date().isoformat(), "kolom": str(kolom),
                              "waarde": None if pd.isna(w) else float(w)})
        self.invoegen("datapunten", rijen, conflict="dataset_id,periode,kolom")
        return dataset_id, overgeslagen

    def zoek_dataset(self, id_of_naam: str) -> dict:
        for filt in ({"id": f"eq.{id_of_naam}"}, {"naam": f"eq.{id_of_naam}"}):
            try:
                gevonden = self.lezen("datasets", filt)
            except SupabaseFout:
                if "id" in filt:
                    continue  # geen geldige uuid: probeer op naam
                raise
            if gevonden:
                return sorted(gevonden, key=lambda d: d["aangemaakt_op"])[-1]
        raise SupabaseFout(f"Geen dataset gevonden met id of naam '{id_of_naam}'.")

    def laad_dataset(self, id_of_naam: str, datumkolom: str = "date") -> pd.DataFrame:
        ds = self.zoek_dataset(id_of_naam)
        punten = self.lezen("datapunten", {"dataset_id": f"eq.{ds['id']}"}, "periode,kolom,waarde", "periode.asc")
        if not punten:
            raise SupabaseFout(f"Dataset '{ds['naam']}' bevat geen datapunten.")
        df = pd.DataFrame(punten).pivot(index="periode", columns="kolom", values="waarde").reset_index()
        df = df.rename(columns={"periode": datumkolom})
        df[datumkolom] = pd.to_datetime(df[datumkolom])
        df.columns.name = None
        return df

    # ---------- laag 3: runs, rapporten, voortgang ----------
    def sla_run_op(self, run_map: Path | str, dataset_id: str, soort: str = "eindmodel", oordeel: Optional[str] = None) -> str:
        run_map = Path(run_map)
        res_pad = run_map / "results.json"
        if not res_pad.exists():
            raise SupabaseFout(f"{res_pad} bestaat niet. Geef de map van een run op (mmm-workspace/runs/<run_id>).")
        res = json.loads(res_pad.read_text(encoding="utf-8"))
        diag_pad = run_map / "diagnostics.json"
        diag = json.loads(diag_pad.read_text(encoding="utf-8")) if diag_pad.exists() else None
        rij = {"dataset_id": dataset_id, "run_id": res.get("run_id", run_map.name), "soort": soort,
               "framework": res.get("framework", "onbekend"), "oordeel": oordeel, "resultaten": res, "diagnostiek": diag}
        run_uuid = self.invoegen("runs", [rij], conflict="dataset_id,run_id", terug=True)[0]["id"]
        self.verwijderen("kanaalresultaten", {"run_uuid": f"eq.{run_uuid}"})
        kanalen = []
        for kanaal, c in (res.get("channel_summary") or {}).items():
            kanalen.append({
                "run_uuid": run_uuid, "kanaal": kanaal, "besteding": c.get("spend"),
                "aandeel_gem": (c.get("share") or {}).get("mean"),
                "roas_gem": (c.get("roas") or {}).get("mean"), "roas_p05": (c.get("roas") or {}).get("p05"),
                "roas_p95": (c.get("roas") or {}).get("p95"), "mroas_gem": (c.get("mroas") or {}).get("mean"),
                "mroas_p05": (c.get("mroas") or {}).get("p05"), "mroas_p95": (c.get("mroas") or {}).get("p95"),
            })
        self.invoegen("kanaalresultaten", kanalen)
        return run_uuid

    def sla_rapport_op(self, run_uuid: str, soort: str, bestand: Path | str) -> None:
        inhoud = Path(bestand).read_text(encoding="utf-8")
        self.verwijderen("rapporten", {"run_uuid": f"eq.{run_uuid}", "soort": f"eq.{soort}"})
        self.invoegen("rapporten", [{"run_uuid": run_uuid, "soort": soort, "inhoud": inhoud}])

    def sla_budget_op(self, run_uuid: str, bestand: Path | str) -> None:
        plan = json.loads(Path(bestand).read_text(encoding="utf-8"))
        self.verwijderen("budgetplannen", {"run_uuid": f"eq.{run_uuid}"})
        self.invoegen("budgetplannen", [{"run_uuid": run_uuid, "plan": plan}])

    def sla_spec_op(self, dataset_id: str, bestand: Path | str) -> None:
        import yaml
        spec = yaml.safe_load(Path(bestand).read_text(encoding="utf-8"))
        self.invoegen("specs", [{"dataset_id": dataset_id, "spec": spec}])

    def zet_stap(self, dataset_id: str, stap: str, status: str, notitie: Optional[str] = None) -> None:
        self.invoegen("stappen", [{"dataset_id": dataset_id, "stap": stap, "status": status, "notitie": notitie,
                                   "bijgewerkt_op": pd.Timestamp.now(tz="UTC").isoformat()}], conflict="dataset_id,stap")

    def lijst_runs(self, dataset_id: str) -> list[dict]:
        return self.lezen("runs", {"dataset_id": f"eq.{dataset_id}"}, "id,run_id,soort,framework,oordeel,aangemaakt_op", "aangemaakt_op.desc")
