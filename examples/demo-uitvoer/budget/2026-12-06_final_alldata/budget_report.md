# Budget scenarios — pymc-marketing (2026-12-06_final_alldata)

Current spend 2,586,522 across 3 channels. Amounts cover the training window (104 periods, 2022-01-03 → 2023-12-25).
Gains are in EUR, vs today's allocation, with 90% intervals.

## Recommendation at today's budget

**Moderate (±25%): expected gain vs today +234,252 [+193,980, +269,586], 100% chance of beating today.**

- Increase: social, email
- Decrease: paid_search
- Large (±50%): adds only +21% over Moderate (±25%) for larger moves — diminishing returns.

## The guardrail ladder at today's budget

| Guardrail | Expected gain | Gain as % of outcome | P(better than today) | Extrapolates |
|---|---|---|---|---|
| Small adjustments (±10%) | +175,750 [+155,094, +193,686] | +1.7% [+1.5%, +1.9%] | 100% | no |
| Moderate (±25%) | +234,252 [+193,980, +269,586] | +2.3% [+1.9%, +2.6%] | 100% | no |
| Large (±50%) | +283,552 [+209,165, +356,069] | +2.7% [+2.0%, +3.5%] | 100% | no |
| Aggressive (0–2×, extrapolates) | +286,195 [+210,742, +359,882] | +2.8% [+2.0%, +3.5%] | 100% | no |

### Allocation by guardrail (change vs today)

| Channel | Today | Small adjustments (±10%) | Moderate (±25%) | Large (±50%) | Aggressive (0–2×, extrapolates) |
|---|---|---|---|---|---|
| paid_search | 1,585,060 | -6% | -8% | -12% | -12% |
| social | 781,788 | +10% | +10% | +10% | +10% |
| email | 219,675 | +10% | +24% | +49% | +50% |

## Budget levels

| Total budget | Guardrail | Change vs today | Gain vs scaling today's mix | P(beats scaled mix) | Δ outcome per Δ budget |
|---|---|---|---|---|---|
| -20% | Small adjustments (±10%) | guardrail too tight for this budget | — | — | — |
| -20% | Moderate (±25%) | -1,141,325 [-1,198,288, -1,091,741] | +128,529 [+114,003, +144,071] | 100% | 2.21 [2.11, 2.32] |
| -20% | Large (±50%) | -674,735 [-809,694, -536,559] | +595,119 [+465,897, +732,038] | 100% | 1.3 [1.04, 1.57] |
| -20% | Aggressive (0–2×, extrapolates) | -678,281 [-814,177, -538,191] | +591,573 [+462,780, +730,822] | 100% | 1.31 [1.04, 1.57] |
| -10% | Small adjustments (±10%) | guardrail too tight for this budget | — | — | — |
| -10% | Moderate (±25%) | -212,695 [-273,889, -145,048] | +401,813 [+335,874, +463,928] | 100% | 0.822 [0.561, 1.06] |
| -10% | Large (±50%) | -176,379 [-269,651, -82,271] | +438,128 [+333,254, +534,324] | 100% | 0.682 [0.318, 1.04] |
| -10% | Aggressive (0–2×, extrapolates) | -177,071 [-270,505, -82,873] | +437,437 [+331,861, +534,454] | 100% | 0.685 [0.32, 1.05] |
| +10% | Small adjustments (±10%) | guardrail too tight for this budget | — | — | — |
| +10% | Moderate (±25%) | +640,756 [+594,728, +680,199] | +58,134 [+35,574, +76,806] | 100% | 2.48 [2.3, 2.63] |
| +10% | Large (±50%) | +699,158 [+610,275, +771,051] | +116,537 [+51,236, +167,537] | 100% | 2.7 [2.36, 2.98] |
| +10% | Aggressive (0–2×, extrapolates) | +707,451 [+566,833, +825,418] | +124,830 [+5,330, +232,750] | 96% | 2.74 [2.19, 3.19] |
| +20% | Small adjustments (±10%) | guardrail too tight for this budget | — | — | — |
| +20% | Moderate (±25%) | +1,002,695 [+941,324, +1,059,849] | -124,264 [-142,598, -110,736] | 0% | 1.94 [1.82, 2.05] |
| +20% | Large (±50%) | +1,069,962 [+975,050, +1,161,287] | -56,997 [-110,177, -8,676] | 3% | 2.07 [1.88, 2.24] |
| +20% | Aggressive (0–2×, extrapolates) | +1,097,928 [+914,102, +1,249,697] | -29,030 [-161,119, +106,103] | 36% | 2.12 [1.77, 2.42] |

*Change vs today* is the total effect of the new budget and allocation. *Gain vs scaling today's mix* isolates the value of re-allocating. *Δ outcome per Δ budget* is outcome gained per unit of budget added; for a cut, a negative value means outcome went up while spend went down.

- **Budget -20%:** Large (±50%): expected gain vs scaling today's mix +595,119 [+465,897, +732,038], 100% chance of beating scaling today's mix.
- **Budget -10%:** Moderate (±25%): expected gain vs scaling today's mix +401,813 [+335,874, +463,928], 100% chance of beating scaling today's mix.
- **Budget +10%:** Large (±50%): expected gain vs scaling today's mix +116,537 [+51,236, +167,537], 100% chance of beating scaling today's mix.
- **Budget +20%:** No reallocation is confidently better than scaling today's mix (scale every channel by the same factor). Run experiments on the largest channels to sharpen the curves.
