# MMM Data Audit

**Data**: `data/demo/swiss_sense_synthetisch.csv`  
**Target framework**: pymc-marketing  
**Audited**: 2026-12-17T10:20:02  
**Verdict**: ⚠️ WARN

| | |
|---|---|
| Rows / periods | 208 / 208 |
| Channels | 14 |
| Controls | 11 |
| Experiments | 1 |
| Blocking issues | 0 |
| Warnings | 16 |

## Warnings

These shape how the model must be specified and how its results should be read.

1. 24 numeric columns in the file are not in the spec: ['omzet', 'omzet_slapen', 'omzet_beddengoed', 'omzet_online', 'tv_grp', 'radio_grp', 'online_video_impressies', 'meta_impressies'].... Confirm none of them is a driver you meant to include — an omitted driver is attributed to whatever correlates with it, usually media.
2. 'tv' has no spend in 59% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
3. 'radio' has no spend in 60% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
4. 'tiktok' has no spend in 78% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
5. 'folders' is 1.4% missing. For spend, a missing value almost always means zero spend and should be filled with 0; for a target or a control it means the period is unusable and filling it with 0 invents data. Decide per column — never with a blanket fillna.
6. 'pr_influencers' has no spend in 88% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
7. 'kameo_media' has no spend in 72% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
8. 'winkels_nl' barely varies (CV=0.02). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
9. 'consumentenvertrouwen_grote_aankopen' barely varies (CV=-0.24). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
10. 'prijsindex_woninginrichting' barely varies (CV=0.02). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
11. 'concurrent_mediadruk' barely varies (CV=0.15). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
12. kameo_media and winkels_nl are correlated at r=0.857. The model cannot tell their effects apart from this data — whatever split it reports is the prior's opinion. Merge them, drop one, or break the correlation with an experiment or a deliberate flighting change.
13. Roughly 3.5 observations per parameter (208 obs, ~59 params). Below 10 the model leans on priors for most of its answers. Cut Fourier modes, merge channels, or add geo dimensions before adding complexity.
14. 'pr_influencers' correlates best with the target 6 periods later (r=0.182 vs -0.025 at lag 0). Make sure l_max is at least 8 so the adstock can reach that far.
15. Seasonal strength 0.906 — very strong. Seasonality and media compete for the same variance when campaigns are flighted seasonally. Use explicit holiday/event flags alongside Fourier terms so the model attributes the sharp peaks to the calendar rather than to whatever ran during them.
16. Channels with no experiment: ['affiliate', 'display', 'folders', 'kameo_media', 'online_video', 'pr_influencers', 'radio', 'search_brand', 'search_generic', 'shopping_pmax', 'tiktok', 'tv']. Their effects rest on observational identification alone; present them with wider ranges than the tested channels.

## Parameter budget

208 observations for roughly 59 parameters (**3.53** obs per parameter).

## Collinearity (VIF)

| Channel | VIF |
|---|---|
| search_brand | 4.15 |
| affiliate | 3.69 |
| tv | 3.68 |
| folders | 3.0 |
| radio | 2.64 |
| shopping_pmax | 2.38 |
| search_generic | 2.17 |
| kameo_media | 2.1 |
| meta | 1.84 |
| online_video | 1.81 |
| tiktok | 1.63 |
| email_sends | 1.63 |
| display | 1.23 |
| pr_influencers | 1.09 |

| Variable A | Variable B | r |
|---|---|---|
| kameo_media | winkels_nl | 0.857 |

## Channel-target relationship

| Channel | r (lag 0) | Best lag | r at best lag |
|---|---|---|---|
| pr_influencers | -0.025 | 6 | 0.182 |
| kameo_media | 0.127 | 0 | 0.127 |
| display | 0.207 | 0 | 0.207 |
| shopping_pmax | 0.271 | 0 | 0.271 |
| online_video | 0.288 | 1 | 0.321 |
| radio | 0.332 | 1 | 0.482 |
| search_generic | 0.369 | 0 | 0.369 |
| meta | 0.385 | 0 | 0.385 |
| tiktok | 0.386 | 0 | 0.386 |
| email_sends | 0.473 | 0 | 0.473 |
| tv | 0.497 | 1 | 0.601 |
| affiliate | 0.736 | 0 | 0.736 |
| folders | 0.753 | 0 | 0.753 |
| search_brand | 0.799 | 0 | 0.799 |

## Confounder coverage

| Driver | Present |
|---|---|
| Price / promotion | yes |
| Distribution / availability | yes |
| Non-media treatments declared | no |

---
*Generated by agent-mmm data audit engine*
