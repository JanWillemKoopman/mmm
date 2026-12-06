"""Priors voor het Udenhout-model (fase 7): standaardaanbeveling + bewuste aanpassingen.

1. Draait de prior-engine van agent-mmm op mmm-workspace/spec.yaml.
2. Past daarna een paar dingen aan, elk met reden (zie AANPASSINGEN hieronder).
3. Schrijft mmm-workspace/priors/model_config.json en priors_aanpassingen.md.

Draaien:  .venv-mmm/bin/python scripts/priors_udenhout.py
Daarna:   .venv-mmm/bin/python scripts/prior_predictive_check.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))

from agent_mmm.prior_engine import recommend_priors  # noqa: E402
from agent_mmm.spec import load_spec  # noqa: E402

# Breedte (sd op de geschaalde target, 1 = drukste week ~1.600 leads) van het effect per stuurvariabele.
# Continue variabelen zijn geschaald naar bereik 1, dus 0,15 betekent: tussen laagste en hoogste week
# verwachten we vooraf een effect van hooguit ~2 x 0,15 x 1.600 = ~480 leads (95%).
CONTROL_SIGMA = {
    "leaseprijs_index_geschaald": 0.15,
    "concurrent_bestedingen_geschaald": 0.15,
    "voorraad_occasions_geschaald": 0.15,
    "showroom_actie": 0.2,
    "trend": 0.3,
    "kerstperiode": 0.3,
    "ontbrekende_leadweek": 0.5,
}
# Factor op de breedte van het media-effect per kanaal (saturation_beta). De standaard laat media
# vooraf ~60% van alle leads verklaren; bij een autodealer met 6 vestigingen, vaste klanten en
# loopklanten is 15-40% gangbaarder. Factor 0,5 brengt het midden naar ~30% en laat ruimte van
# ~10% tot ~60%.
MEDIA_BETA_FACTOR = 0.5
# Basislijn en ruis (op de geschaalde target; 1 = drukste week ~1.600 leads). Standaard is te ruim:
# ruis sd 0,5 = ~800 leads per week en levert vooraf negatieve leadaantallen op.
# - startniveau (intercept): mediaan week ~0,75, waarvan vooraf ~30% media -> ~0,5; sd 0,15.
# - seizoen (Fourier): golf van hooguit ~+/-20% -> Laplace b 0,1.
# - ruis (likelihood sigma): HalfNormal 0,1 -> typisch < ~160 leads per week.
INTERCEPT = {"distribution": "Normal", "mu": 0.5, "sigma": 0.15}
FOURIER_B = 0.1
NOISE_SIGMA = 0.1


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="mmm-workspace/spec.yaml")
    ap.add_argument("--out", default="mmm-workspace/priors/model_config.json",
                    help="Variant: eigen pad. De prior-engine schrijft altijd eerst naar de standaardplek; "
                         "draai bij varianten daarna het hoofdmodel opnieuw.")
    args = ap.parse_args()
    spec = load_spec(ROOT / args.spec)
    result = recommend_priors(spec, base=str(ROOT))
    default = ROOT / "mmm-workspace" / "priors" / "model_config.json"
    cfg = json.loads(default.read_text())
    path = ROOT / args.out
    path.parent.mkdir(parents=True, exist_ok=True)
    mc = cfg["model_config"]

    controls = spec.control_columns()
    missing = set(controls) - set(CONTROL_SIGMA)
    if missing:
        print("FOUT: CONTROL_SIGMA past niet bij de controls in de spec:", missing)
        return 1
    mc["gamma_control"] = {"distribution": "Normal", "mu": 0.0,
                           "sigma": [CONTROL_SIGMA[c] for c in controls], "dims": "control"}
    old = mc["saturation_beta"]["sigma"]
    mc["saturation_beta"]["sigma"] = [round(s * MEDIA_BETA_FACTOR, 4) for s in old]

    mc["intercept"] = INTERCEPT
    mc["gamma_fourier"]["b"] = FOURIER_B
    mc["likelihood"]["sigma"]["sigma"] = NOISE_SIGMA

    cfg["aanpassingen"] = {
        "intercept": INTERCEPT, "gamma_fourier_b": FOURIER_B, "likelihood_sigma": NOISE_SIGMA,
        "gamma_control_sigma": dict(zip(controls, mc["gamma_control"]["sigma"])),
        "saturation_beta_factor": MEDIA_BETA_FACTOR,
        "saturation_beta_sigma_voor": old,
    }
    path.write_text(json.dumps(cfg, indent=2))
    (path.parent / "priors_aanpassingen.md").write_text(
        "# Aanpassingen op de standaardpriors (Udenhout)\n\n"
        "- Effect per stuurvariabele: eigen breedte i.p.v. één gedeelde (0,5). "
        + ", ".join(f"`{k}` {v}" for k, v in CONTROL_SIGMA.items()) + ".\n"
        f"- Media-effect (saturation_beta) × {MEDIA_BETA_FACTOR}: midden van het vooraf verwachte "
        "media-aandeel van ~60% naar ~30% van alle leads.\n"
        f"- Startniveau Normal(0,5; 0,15), seizoensgolf Laplace b {FOURIER_B}, ruis HalfNormal {NOISE_SIGMA} "
        "(standaard gaf ~19% negatieve gesimuleerde weken).\n",
        encoding="utf-8",
    )
    print(f"Priors voor {result['n_channels']} kanalen; aanpassingen toegepast -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
