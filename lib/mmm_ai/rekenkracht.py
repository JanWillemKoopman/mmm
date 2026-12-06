"""Is there enough compute here for the next fit, or should it go to Modal?

Claude Code on the web runs every session in a cloud container with a fixed allowance
(typically 4 CPU cores and ~16 GB memory), a foreground command limit of 10 minutes and a
background limit of 2 hours. This module estimates what a planned fit needs and compares it
with what this machine has, before anything runs:

* ``hier``         — fits comfortably; run it in the foreground.
* ``achtergrond``  — fits, but takes longer than a foreground command may run; start it in
                     the background and tell the user how long to wait.
* ``modal``        — too slow or too big for this machine; recommend Modal
                     (``scripts/modal_fit.py``, set up with ``/mmm-modal-inrichten``).

After a fit died, ``na-fout`` reads the exit code and log and says whether it ran out of
memory or time, which also points to Modal.

The time model is a rule of thumb, calibrated on measured pymc-marketing 1.5 fits
(156 weeks, 8 channels, 6 controls, 4 chains on 4 cores):

* 4 x (1000 tune + 500 draws), target_accept 0.90: 31 s sampling
* 4 x (1500 tune + 1000 draws), target_accept 0.95: 50 s sampling
* 4 x (3000 tune + 2000 draws), target_accept 0.97: 173 s sampling (197 s in all), model.nc 217 MB

It is deliberately conservative (rounded up, plus fixed overhead for prior predictive,
posterior predictive and saving). Treat it as an order of magnitude, not a promise.

CLI::

    python3 -I lib/mmm_ai/rekenkracht.py check [--profiel quick|cv|final|smoke] [--runs N]
                                               [--spec PATH] [--weken N --kanalen N --regio N]
    python3 -I lib/mmm_ai/rekenkracht.py na-fout --exit-code N [--log PATH]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

# Sampler profiles (same numbers as fit_runner; duplicated so this module needs no numpy).
PROFIELEN = {
    "smoke": {"draws": 200, "tune": 300, "chains": 2, "target_accept": 0.90},
    "quick": {"draws": 500, "tune": 1000, "chains": 4, "target_accept": 0.90},
    "cv": {"draws": 1000, "tune": 1500, "chains": 4, "target_accept": 0.95},
    "final": {"draws": 2000, "tune": 3000, "chains": 4, "target_accept": 0.97},
}

# Seconds per chain-iteration per (row x channel), by target_accept (higher = longer trajectories).
# Measured: 1.7e-5 (0.90), 1.8e-5 (0.95), 2.8e-5 (0.97); rounded up ~30% to stay on the safe side.
_SEC_PER_ITER_CELL = {0.90: 2.2e-5, 0.95: 2.3e-5, 0.97: 3.6e-5, 0.99: 5.5e-5}
_OVERHEAD_S = 45            # building, prior predictive, posterior predictive, saving
_BYTES_PER_DRAW_CELL = 22.0  # model.nc ~= chains*draws*rows*channels*22 bytes (217 MB measured)
_BASE_RAM_GB = 1.5          # Python + PyTensor compilation
_RAM_FACTOR = 3.0           # peak memory ~ 3x the saved posterior (posterior predictive, copies)

# Limits of a Claude Code on the web session (foreground / background command time).
VOORGROND_S = 8 * 60        # keep a margin under the 10-minute foreground limit
ACHTERGROND_S = 90 * 60     # keep a margin under the 2-hour background limit
RAM_DREMPEL = 0.7           # use at most 70% of the memory that is available


@dataclass
class Machine:
    cpu: float
    ram_gb: float | None
    schijf_vrij_gb: float | None
    cloud: bool


@dataclass
class Inschatting:
    oordeel: str
    minuten: float
    ram_gb: float
    model_mb: float
    schijf_gb: float
    machine: dict
    invoer: dict
    redenen: list[str] = field(default_factory=list)
    advies: str = ""


# --------------------------------------------------------------------------- #
# What this machine has
# --------------------------------------------------------------------------- #
def _cgroup_cpu() -> float | None:
    try:
        quota, period = Path("/sys/fs/cgroup/cpu.max").read_text().split()[:2]
        if quota != "max":
            return int(quota) / int(period)
    except (OSError, ValueError):
        pass
    return None


def _cgroup_ram_gb() -> float | None:
    try:
        raw = Path("/sys/fs/cgroup/memory.max").read_text().strip()
        if raw != "max":
            return int(raw) / 1e9
    except (OSError, ValueError):
        pass
    return None


def _meminfo_gb() -> float | None:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024 / 1e9
    except (OSError, ValueError, IndexError):
        pass
    return None


def machine(path: Path = Path(".")) -> Machine:
    try:
        cores = float(len(os.sched_getaffinity(0)))
    except AttributeError:
        cores = float(os.cpu_count() or 1)
    cg = _cgroup_cpu()
    cpu = min(cores, cg) if cg else cores
    rams = [x for x in (_cgroup_ram_gb(), _meminfo_gb()) if x]
    try:
        vrij = shutil.disk_usage(path).free / 1e9
    except OSError:
        vrij = None
    return Machine(cpu=cpu, ram_gb=min(rams) if rams else None, schijf_vrij_gb=vrij,
                   cloud=os.environ.get("CLAUDE_CODE_REMOTE") == "true")


# --------------------------------------------------------------------------- #
# What the fit needs
# --------------------------------------------------------------------------- #
def _sec_per_cell(target_accept: float) -> float:
    for ta in sorted(_SEC_PER_ITER_CELL):
        if target_accept <= ta + 1e-9:
            return _SEC_PER_ITER_CELL[ta]
    return _SEC_PER_ITER_CELL[max(_SEC_PER_ITER_CELL)]


def schat(weken: int, kanalen: int, regio: int = 1, profiel: str = "final", runs: int = 1,
          m: Machine | None = None, sampler: dict | None = None) -> Inschatting:
    """Estimate time and memory of ``runs`` fits of one model, and judge this machine."""
    m = m or machine()
    s = dict(sampler or PROFIELEN[profiel])
    rijen = max(1, weken) * max(1, regio)
    cellen = rijen * max(1, kanalen)
    iters = s["draws"] + s["tune"]
    golven = math.ceil(s["chains"] / max(1.0, m.cpu))  # chains run in parallel, one per core
    per_run_s = iters * cellen * _sec_per_cell(s["target_accept"]) * golven + _OVERHEAD_S
    totaal_s = per_run_s * max(1, runs)
    model_mb = s["chains"] * s["draws"] * cellen * _BYTES_PER_DRAW_CELL / 1e6
    ram = _BASE_RAM_GB + _RAM_FACTOR * model_mb / 1e3
    schijf = model_mb * max(1, runs) / 1e3

    redenen: list[str] = []
    if m.ram_gb and ram > RAM_DREMPEL * m.ram_gb:
        redenen.append(f"geheugen: nodig ~{ram:.0f} GB, hier beschikbaar ~{m.ram_gb:.0f} GB")
    if m.schijf_vrij_gb is not None and schijf > 0.8 * m.schijf_vrij_gb:
        redenen.append(f"schijf: nodig ~{schijf:.1f} GB, hier vrij ~{m.schijf_vrij_gb:.1f} GB")
    if totaal_s > ACHTERGROND_S:
        redenen.append(f"tijd: ~{totaal_s / 60:.0f} minuten, langer dan een sessie veilig kan rekenen")

    if redenen:
        oordeel = "modal"
        advies = ("Dit is te zwaar voor deze computer. Advies: reken dit met Modal (rekenkracht in de cloud, "
                  "je betaalt per minuut). Eenmalig instellen met /mmm-modal-inrichten, daarna "
                  "scripts/modal_fit.py. Alternatief: een lichter profiel, minder runs of minder regio's.")
    elif totaal_s > VOORGROND_S:
        oordeel = "achtergrond"
        advies = (f"Dit kan hier, maar duurt ~{math.ceil(totaal_s / 60)} minuten. Start het op de achtergrond, "
                  "zeg de gebruiker vooraf hoe lang het duurt, en wacht tot het klaar is.")
    else:
        oordeel = "hier"
        advies = f"Dit kan hier, in ~{max(1, math.ceil(totaal_s / 60))} minuten."
    return Inschatting(
        oordeel=oordeel, minuten=round(totaal_s / 60, 1), ram_gb=round(ram, 1), model_mb=round(model_mb),
        schijf_gb=round(schijf, 2), machine=asdict(m),
        invoer={"weken": weken, "kanalen": kanalen, "regio": regio, "profiel": profiel, "runs": runs, **s},
        redenen=redenen, advies=advies)


def uit_spec(spec_path: Path) -> dict:
    """Weeks, channels and regions of a project from its spec.yaml and data file."""
    import yaml  # only needed for this helper

    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
    kanalen = len(spec.get("channels") or [])
    regio = len((spec.get("geo") or {}).get("geos") or []) or 1
    weken = 0
    data = spec.get("data_path")
    if data:
        p = Path(data)
        if not p.is_absolute() and not p.exists():
            # data_path is relative to the repository root; the spec sits in mmm-workspace/
            for root in [spec_path.parent, *spec_path.resolve().parents]:
                if (root / data).exists():
                    p = root / data
                    break
        try:
            with p.open(encoding="utf-8") as f:
                rijen = sum(1 for _ in f) - 1
            weken = max(1, rijen // regio)
        except OSError:
            weken = 0
    return {"weken": weken, "kanalen": kanalen, "regio": regio}


# --------------------------------------------------------------------------- #
# After a fit died
# --------------------------------------------------------------------------- #
_OOM_RE = re.compile(r"MemoryError|Killed|out of memory|Cannot allocate memory|std::bad_alloc|OOM", re.I)
_TIME_RE = re.compile(r"timed? ?out|Timeout|exceeded .*time", re.I)


def na_fout(exit_code: int | None, log: str = "") -> dict:
    """Classify a failed fit: memory, time, or something else (then Modal will not help)."""
    if exit_code in (137, -9) or _OOM_RE.search(log or ""):
        oorzaak = "geheugen"
    elif exit_code in (124, 143, -15) or _TIME_RE.search(log or ""):
        oorzaak = "tijd"
    else:
        return {"oorzaak": "anders", "modal": False,
                "advies": "Dit is geen tekort aan rekenkracht. Lees de foutmelding; Modal lost dit niet op."}
    return {"oorzaak": oorzaak, "modal": True,
            "advies": (f"De berekening stopte door te weinig {'geheugen' if oorzaak == 'geheugen' else 'tijd'} "
                       "op deze computer. Advies: ga verder met Modal (/mmm-modal-inrichten, daarna "
                       "scripts/modal_fit.py), of kies een lichter profiel.")}


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Is er genoeg rekenkracht voor de volgende fit?")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--profiel", default="final", choices=sorted(PROFIELEN))
    c.add_argument("--runs", type=int, default=1, help="aantal fits achter elkaar (varianten x CV-delen)")
    c.add_argument("--spec", default="mmm-workspace/spec.yaml")
    c.add_argument("--weken", type=int)
    c.add_argument("--kanalen", type=int)
    c.add_argument("--regio", type=int)
    c.add_argument("--json", action="store_true")
    f = sub.add_parser("na-fout")
    f.add_argument("--exit-code", type=int)
    f.add_argument("--log")
    a = ap.parse_args(argv)

    if a.cmd == "na-fout":
        log = Path(a.log).read_text(errors="replace")[-20000:] if a.log and Path(a.log).exists() else ""
        print(json.dumps(na_fout(a.exit_code, log), indent=2, ensure_ascii=False))
        return 0

    vorm = {"weken": 0, "kanalen": 0, "regio": 1}
    if Path(a.spec).exists():
        vorm.update(uit_spec(Path(a.spec)))
    for k in ("weken", "kanalen", "regio"):
        if getattr(a, k):
            vorm[k] = getattr(a, k)
    if not vorm["weken"] or not vorm["kanalen"]:
        print("Geef --weken en --kanalen, of een spec met data (--spec).", file=sys.stderr)
        return 2
    r = schat(vorm["weken"], vorm["kanalen"], vorm["regio"], a.profiel, a.runs)
    if a.json:
        print(json.dumps(asdict(r), indent=2, ensure_ascii=False))
    else:
        print(f"Oordeel: {r.oordeel}")
        print(f"Schatting: ~{r.minuten} min, ~{r.ram_gb} GB geheugen, modelbestand ~{r.model_mb} MB per run")
        mm = r.machine
        print(f"Deze computer: {mm['cpu']:g} kernen, ~{(mm['ram_gb'] or 0):.0f} GB geheugen, "
              f"{'cloudsessie' if mm['cloud'] else 'eigen computer'}")
        for x in r.redenen:
            print(f"- {x}")
        print(f"Advies: {r.advies}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
