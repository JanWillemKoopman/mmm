# Budget scenarios — pymc-marketing (2026-12-06_udenhout_final_B)

Current spend 3,002,553 across 7 channels. Amounts cover the training window (156 periods, 2023-01-02 → 2025-12-22).
Gains are in leads, vs today's allocation, with 90% intervals.

## Recommendation at today's budget

**Large (±50%): expected gain vs today +3,634 [+1,199, +6,506], 99% chance of beating today.**

- Increase: occasionplatforms, google_search, meta, display
- Decrease: radio, buitenreclame, youtube
- Aggressive (0–2×, extrapolates): not recommended — relies on response curves beyond 1.5× historical spend (by design). Test before acting.

## The guardrail ladder at today's budget

| Guardrail | Expected gain | Gain as % of outcome | P(better than today) | Extrapolates |
|---|---|---|---|---|
| Small adjustments (±10%) | +938 [+124, +1,868] | +0.5% [+0.1%, +1.0%] | 99% | no |
| Moderate (±25%) | +2,061 [+115, +4,396] | +1.1% [+0.1%, +2.4%] | 98% | no |
| Large (±50%) | +3,634 [+1,199, +6,506] | +2.0% [+0.7%, +3.6%] | 99% | no |
| Aggressive (0–2×, extrapolates) | +6,073 [+1,715, +11,551] | +3.3% [+0.9%, +6.3%] | 99% | no |

### Allocation by guardrail (change vs today)

| Channel | Today | Small adjustments (±10%) | Moderate (±25%) | Large (±50%) | Aggressive (0–2×, extrapolates) |
|---|---|---|---|---|---|
| google_search | 820,118 | +0% | +0% | +10% | +21% |
| meta | 570,248 | -0% | -1% | +10% | +24% |
| occasionplatforms | 726,314 | +10% | +25% | +25% | +50% |
| radio | 439,517 | -10% | -25% | -50% | -100% |
| display | 173,973 | -0% | -0% | +21% | +25% |
| buitenreclame | 166,300 | -10% | -25% | -50% | -100% |
| youtube | 106,084 | -10% | -25% | -50% | -100% |

## Budget levels

| Total budget | Guardrail | Change vs today | Gain vs scaling today's mix | P(beats scaled mix) | Δ outcome per Δ budget |
|---|---|---|---|---|---|
| -20% | Small adjustments (±10%) | guardrail too tight for this budget | — | — | — |
| -20% | Moderate (±25%) | -6,515 [-10,731, -3,382] | +992 [-362, +2,362] | 82% | 0.0108 [0.00563, 0.0179] |
| -20% | Large (±50%) | -3,918 [-6,259, -1,891] | +3,589 [+967, +6,485] | 100% | 0.00652 [0.00315, 0.0104] |
| -20% | Aggressive (0–2×, extrapolates) | -57 [-2,515, +2,397] | +7,450 [+2,827, +13,101] | 99% | 9.48e-05 [-0.00399, 0.00419] |
| -10% | Small adjustments (±10%) | -3,431 [-5,475, -2,030] | -0 [-0, +0] | 0% | 0.0114 [0.00676, 0.0182] |
| -10% | Moderate (±25%) | -1,757 [-3,528, +11] | +1,674 [-346, +4,307] | 89% | 0.00585 [-3.54e-05, 0.0118] |
| -10% | Large (±50%) | +165 [-1,182, +1,991] | +3,596 [+984, +6,776] | 99% | -0.00055 [-0.00663, 0.00394] |
| -10% | Aggressive (0–2×, extrapolates) | +3,247 [+60, +6,761] | +6,678 [+2,449, +11,992] | 99% | -0.0108 [-0.0225, -0.000199] |
| +10% | Small adjustments (±10%) | +2,947 [+1,659, +4,835] | +2 [-9, +16] | 55% | 0.00996 [0.00561, 0.0163] |
| +10% | Moderate (±25%) | +5,192 [+2,853, +8,604] | +2,202 [+779, +3,957] | 99% | 0.0173 [0.0095, 0.0287] |
| +10% | Large (±50%) | +6,474 [+2,499, +11,888] | +3,484 [+710, +7,225] | 99% | 0.0216 [0.00832, 0.0396] |
| +10% | Aggressive (0–2×, extrapolates) | +8,449 [+3,480, +14,970] | +5,460 [+1,702, +10,080] | 99% | 0.0281 [0.0116, 0.0499] |
| +20% | Small adjustments (±10%) | guardrail too tight for this budget | — | — | — |
| +20% | Moderate (±25%) | +6,527 [+3,580, +10,848] | +1,015 [+474, +1,722] | 99% | 0.0109 [0.00596, 0.0181] |
| +20% | Large (±50%) | +8,948 [+4,379, +15,380] | +3,437 [+842, +6,766] | 99% | 0.0149 [0.00729, 0.0256] |
| +20% | Aggressive (0–2×, extrapolates) | +10,367 [+5,030, +17,733] | +4,855 [+1,831, +9,020] | 98% | 0.0173 [0.00838, 0.0295] |

*Change vs today* is the total effect of the new budget and allocation. *Gain vs scaling today's mix* isolates the value of re-allocating. *Δ outcome per Δ budget* is outcome gained per unit of budget added; for a cut, a negative value means outcome went up while spend went down.

- **Budget -20%:** Large (±50%): expected gain vs scaling today's mix +3,589 [+967, +6,485], 100% chance of beating scaling today's mix.
- **Budget -10%:** Large (±50%): expected gain vs scaling today's mix +3,596 [+984, +6,776], 99% chance of beating scaling today's mix.
- **Budget +10%:** Large (±50%): expected gain vs scaling today's mix +3,484 [+710, +7,225], 99% chance of beating scaling today's mix.
- **Budget +20%:** Large (±50%): expected gain vs scaling today's mix +3,437 [+842, +6,766], 99% chance of beating scaling today's mix.

## Notes

- Not optimised (no spend or curve): ['nieuwsbrief_verzonden'].
