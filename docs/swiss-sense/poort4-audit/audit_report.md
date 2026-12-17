# MMM Data Audit

**Data**: `data/demo/swiss_sense_synthetisch.csv`  
**Target framework**: pymc-marketing  
**Audited**: 2026-12-17T07:26:46  
**Verdict**: ⚠️ WARN

| | |
|---|---|
| Rows / periods | 208 / 208 |
| Channels | 14 |
| Controls | 11 |
| Experiments | 0 |
| Blocking issues | 0 |
| Warnings | 16 |

## Warnings

These shape how the model must be specified and how its results should be read.

1. 20 numeric columns in the file are not in the spec: ['omzet_slapen', 'omzet_beddengoed', 'omzet_winkel', 'omzet_online', 'tv_grp', 'radio_grp', 'online_video_impressies', 'meta_impressies'].... Confirm none of them is a driver you meant to include — an omitted driver is attributed to whatever correlates with it, usually media.
2. 'tv' has no spend in 59% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
3. 'radio' has no spend in 60% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
4. 'tiktok' has no spend in 78% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
5. 'folders' is 1.4% missing. For spend, a missing value almost always means zero spend and should be filled with 0; for a target or a control it means the period is unusable and filling it with 0 invents data. Decide per column — never with a blanket fillna.
6. 'pr_influencers' has no spend in 88% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
7. 'kameo_media' has no spend in 72% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
8. 2 target periods beyond 4.0 sd: ['2024-11-25', '2025-11-24']. Identify each one before modelling — a promotion, a stockout, a data error and a genuine spike each need a different treatment, and only the data error should be removed.
9. 'winkels_nl' barely varies (CV=0.02). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
10. 'consumentenvertrouwen_grote_aankopen' barely varies (CV=-0.24). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
11. 'prijsindex_woninginrichting' barely varies (CV=0.02). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
12. 'concurrent_mediadruk' barely varies (CV=0.15). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
13. kameo_media and winkels_nl are correlated at r=0.857. The model cannot tell their effects apart from this data — whatever split it reports is the prior's opinion. Merge them, drop one, or break the correlation with an experiment or a deliberate flighting change.
14. Roughly 3.5 observations per parameter (208 obs, ~59 params). Below 10 the model leans on priors for most of its answers. Cut Fourier modes, merge channels, or add geo dimensions before adding complexity.
15. Seasonal strength 0.828 — very strong. Seasonality and media compete for the same variance when campaigns are flighted seasonally. Use explicit holiday/event flags alongside Fourier terms so the model attributes the sharp peaks to the calendar rather than to whatever ran during them.
16. No experiments recorded. Without at least one incrementality test the model has no external anchor: several very different attributions fit this data equally well, and the one it reports is the one the priors preferred.

## Parameter budget

208 observations for roughly 59 parameters (**3.53** obs per parameter).

## Collinearity (VIF)

| Channel | VIF |
|---|---|
| search_brand | 4.1 |
| tv | 3.67 |
| affiliate | 3.11 |
| folders | 3.0 |
| radio | 2.66 |
| shopping_pmax | 2.38 |
| search_generic | 2.17 |
| kameo_media | 2.14 |
| online_video | 1.82 |
| meta | 1.81 |
| tiktok | 1.62 |
| email_sends | 1.56 |
| display | 1.22 |
| pr_influencers | 1.09 |

| Variable A | Variable B | r |
|---|---|---|
| kameo_media | winkels_nl | 0.857 |

## Channel-target relationship

| Channel | r (lag 0) | Best lag | r at best lag |
|---|---|---|---|
| pr_influencers | -0.01 | 7 | 0.132 |
| kameo_media | 0.105 | 1 | 0.116 |
| display | 0.284 | 0 | 0.284 |
| shopping_pmax | 0.287 | 0 | 0.287 |
| online_video | 0.295 | 0 | 0.295 |
| radio | 0.344 | 1 | 0.477 |
| tiktok | 0.391 | 0 | 0.391 |
| search_generic | 0.402 | 0 | 0.402 |
| meta | 0.452 | 0 | 0.452 |
| tv | 0.48 | 1 | 0.596 |
| email_sends | 0.495 | 0 | 0.495 |
| folders | 0.728 | 0 | 0.728 |
| search_brand | 0.793 | 0 | 0.793 |
| affiliate | 0.871 | 0 | 0.871 |

## Confounder coverage

| Driver | Present |
|---|---|
| Price / promotion | yes |
| Distribution / availability | yes |
| Non-media treatments declared | no |

---
*Generated by agent-mmm data audit engine*
