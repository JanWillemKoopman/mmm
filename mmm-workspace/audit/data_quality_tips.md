# Data quality: improvement plan

Audit verdict: **WARN** · 208 periods · weekly · greenfield

## Scorecard

| Area | Status |
|---|---|
| History and granularity | 🟢 good |
| Completeness and integrity | 🟠 needs work |
| Spend and delivery metrics | 🟠 needs work |
| Variation and identifiability | 🟠 needs work |
| Business drivers (controls) | 🟢 good |
| Experiments | 🟡 minor |
| Events and context | 🟢 good |
| Geography | 🟢 good |

## Tips, most important first

### 1. Spend columns have blanks instead of zeros — *high*

- **Evidence:** Missing %: {'folders': 1.44}.
- **Why it matters:** A blank is ambiguous — no spend, or no data? Filling blindly invents or deletes activity.
- **Now (this model):** Confirm with the channel owner, then fill true zeros with 0 and treat the rest as missing.
- **Going forward (data collection):** Make every spend feed emit explicit 0 for dark periods, so a blank always means 'data missing'.

### 2. Channels with spend but no delivery metric — *high*

- **Evidence:** No impressions/GRPs/clicks for: ['tv', 'radio', 'online_video', 'meta', 'tiktok', 'search_brand', 'search_generic', 'shopping_pmax', 'display', 'affiliate', 'folders', 'pr_influencers', 'kameo_media'].
- **Why it matters:** Spend mixes price and volume: a CPM rise looks like more media. Delivery metrics let the model separate the two and make cost sanity checks possible.
- **Now (this model):** Proceed on spend, but treat channels with big CPM swings with caution.
- **Going forward (data collection):** Export impressions (digital), GRPs/TRPs (TV, radio) or clicks alongside spend, from the same source and on the same date basis.

### 3. Channels move together — *high*

- **Evidence:** correlated pairs kameo_media~winkels_nl (r=0.857).
- **Why it matters:** The data cannot split credit between channels that always move together; the split comes from priors.
- **Now (this model):** Group the correlated channels or report them jointly.
- **Going forward (data collection):** Plan variation on purpose: stagger launches, alternate flighting between channels, or run geo splits. Independent variation is the raw material of MMM.

### 4. Channels with almost no variation — *high*

- **Evidence:** Low variation (CV<0.15): ['winkels_nl', 'consumentenvertrouwen_grote_aankopen', 'prijsindex_woninginrichting', 'concurrent_mediadruk'].
- **Why it matters:** A channel that never changes cannot be measured; its coefficient is the prior.
- **Now (this model):** Report these as assumptions, not estimates.
- **Going forward (data collection):** Run pulse tests: 2-4 week spend changes of ±30-50%, or a geo holdout, once a year.

### 5. Too many parameters for the data — *high*

- **Evidence:** 3.53 observations per parameter (208 obs, ~59 params).
- **Why it matters:** Below ~10 per parameter, priors drive most of the answer.
- **Now (this model):** Group small channels, reduce Fourier terms, drop controls that do not move the target.
- **Going forward (data collection):** Collect geo-level data or a finer grain to add observations without adding parameters.

### 6. Channels never tested — *nice to have*

- **Evidence:** ['affiliate', 'display', 'folders', 'kameo_media', 'online_video', 'pr_influencers', 'radio', 'search_brand', 'search_generic', 'shopping_pmax', 'tiktok', 'tv'].
- **Why it matters:** Their effects rest on observational data alone.
- **Now (this model):** Show them with wider ranges than tested channels.
- **Going forward (data collection):** Rotate tests across the largest untested channels, biggest spend first.

## Better use of this dataset

- **Unused exposure columns.** ['tv_grp', 'radio_grp', 'online_video_impressies', 'meta_impressies', 'tiktok_impressies', 'display_impressies'] are in the data but not the spec. Looks like a delivery metric — pair it with its spend column as the channel's exposure input.
- **Other unused numeric columns.** ['omzet', 'omzet_slapen', 'omzet_beddengoed', 'omzet_online', 'search_brand_klikken', 'search_generic_klikken', 'shopping_klikken', 'folders_oplage', 'kameo_live', 'merkzoekopdrachten'].... Confirm each is not a driver. An omitted driver is credited to whatever correlates with it.

## Data collection checklist for the next refresh

- [ ] Make every spend feed emit explicit 0 for dark periods, so a blank always means 'data missing'.
- [ ] Export impressions (digital), GRPs/TRPs (TV, radio) or clicks alongside spend, from the same source and on the same date basis.
- [ ] Plan variation on purpose: stagger launches, alternate flighting between channels, or run geo splits. Independent variation is the raw material of MMM.
- [ ] Run pulse tests: 2-4 week spend changes of ±30-50%, or a geo holdout, once a year.
- [ ] Collect geo-level data or a finer grain to add observations without adding parameters.
