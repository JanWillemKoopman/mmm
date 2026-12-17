# MMM Data Audit

**Data**: `mmm-workspace/data/swiss_sense_modeldata.csv`  
**Target framework**: pymc-marketing  
**Audited**: 2026-12-17T16:02:03  
**Verdict**: ⚠️ WARN

| | |
|---|---|
| Rows / periods | 208 / 208 |
| Channels | 12 |
| Controls | 23 |
| Experiments | 1 |
| Blocking issues | 0 |
| Warnings | 16 |

## Warnings

These shape how the model must be specified and how its results should be read.

1. 34 numeric columns in the file are not in the spec: ['omzet', 'omzet_slapen', 'omzet_beddengoed', 'omzet_online', 'search_brand', 'affiliate', 'tv_grp', 'radio_grp'].... Confirm none of them is a driver you meant to include — an omitted driver is attributed to whatever correlates with it, usually media.
2. 'tv' has no spend in 59% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
3. 'radio' has no spend in 59% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
4. 'tiktok' has no spend in 78% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
5. 'pr_influencers' has no spend in 88% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
6. 'kameo_media' has no spend in 72% of periods. A bursty channel is informative (on/off contrast identifies the effect) but its saturation curve is only pinned down over the range it actually ran.
7. 1 target periods beyond 4.0 sd: ['2025-11-24']. Identify each one before modelling — a promotion, a stockout, a data error and a genuine spike each need a different treatment, and only the data error should be removed.
8. 'consumentenvertrouwen_grote_aankopen_z' barely varies (CV=-2927339757790822.00). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
9. 'prijsindex_woninginrichting_z' barely varies (CV=-314767715891486.25). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
10. 'trend_z' barely varies (CV=-14636698788954112.00). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
11. 'concurrent_mediadruk_z' barely varies (CV=-7806239354108860.00). Its coefficient is determined almost entirely by the prior. Report it as an assumption, not an estimate — or run an experiment to create the variation the history lacks.
12. kameo_media and winkels_nl_z are correlated at r=0.859. The model cannot tell their effects apart from this data — whatever split it reports is the prior's opinion. Merge them, drop one, or break the correlation with an experiment or a deliberate flighting change.
13. Roughly 3.3 observations per parameter (208 obs, ~63 params). Below 10 the model leans on priors for most of its answers. Cut Fourier modes, merge channels, or add geo dimensions before adding complexity.
14. 'pr_influencers' correlates negatively with the target (r=-0.176 at lag 0, best r=-0.176 at lag 0). Three usual causes: the spend is dated by invoice rather than delivery; the channel is switched on when sales fall (reverse causality); or it is a defensive channel in a declining segment. None is fixed by the model.
15. Seasonal strength 0.870 — very strong. Seasonality and media compete for the same variance when campaigns are flighted seasonally. Use explicit holiday/event flags alongside Fourier terms so the model attributes the sharp peaks to the calendar rather than to whatever ran during them.
16. Channels with no experiment: ['display', 'folders', 'kameo_media', 'online_video', 'pr_influencers', 'radio', 'search_generic', 'shopping_pmax', 'tiktok', 'tv']. Their effects rest on observational identification alone; present them with wider ranges than the tested channels.

## Parameter budget

208 observations for roughly 63 parameters (**3.3** obs per parameter).

## Collinearity (VIF)

| Channel | VIF |
|---|---|
| tv | 3.94 |
| radio | 2.96 |
| kameo_media | 2.0 |
| folders | 1.96 |
| online_video | 1.86 |
| search_generic | 1.77 |
| meta | 1.56 |
| shopping_pmax | 1.53 |
| email_sends | 1.53 |
| tiktok | 1.51 |
| display | 1.22 |
| pr_influencers | 1.05 |

| Variable A | Variable B | r |
|---|---|---|
| kameo_media | winkels_nl_z | 0.859 |

## Channel-target relationship

| Channel | r (lag 0) | Best lag | r at best lag |
|---|---|---|---|
| pr_influencers | -0.176 | 0 | -0.176 |
| kameo_media | 0.162 | 0 | 0.162 |
| radio | 0.22 | 6 | -0.257 |
| online_video | 0.222 | 1 | 0.233 |
| tiktok | 0.222 | 8 | 0.318 |
| display | 0.222 | 0 | 0.222 |
| meta | 0.302 | 0 | 0.302 |
| email_sends | 0.303 | 0 | 0.303 |
| tv | 0.343 | 0 | 0.343 |
| folders | 0.432 | 0 | 0.432 |
| shopping_pmax | 0.453 | 0 | 0.453 |
| search_generic | 0.486 | 0 | 0.486 |

## Confounder coverage

| Driver | Present |
|---|---|
| Price / promotion | yes |
| Distribution / availability | yes |
| Non-media treatments declared | no |

---
*Generated by agent-mmm data audit engine*
