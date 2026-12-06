# Data quality: improvement plan

Audit verdict: **WARN** · 104 periods · weekly · greenfield

## Scorecard

| Area | Status |
|---|---|
| History and granularity | 🟢 good |
| Completeness and integrity | 🟢 good |
| Spend and delivery metrics | 🟠 needs work |
| Variation and identifiability | 🟠 needs work |
| Business drivers (controls) | 🟠 needs work |
| Experiments | 🟠 needs work |
| Events and context | 🟠 needs work |
| Geography | 🟢 good |

## Tips, most important first

### 1. Channels with spend but no delivery metric — *high*

- **Evidence:** No impressions/GRPs/clicks for: ['paid_search', 'social', 'email'].
- **Why it matters:** Spend mixes price and volume: a CPM rise looks like more media. Delivery metrics let the model separate the two and make cost sanity checks possible.
- **Now (this model):** Proceed on spend, but treat channels with big CPM swings with caution.
- **Going forward (data collection):** Export impressions (digital), GRPs/TRPs (TV, radio) or clicks alongside spend, from the same source and on the same date basis.

### 2. Channels with almost no variation — *high*

- **Evidence:** Low variation (CV<0.15): ['price_index', 'competitor_spend'].
- **Why it matters:** A channel that never changes cannot be measured; its coefficient is the prior.
- **Now (this model):** Report these as assumptions, not estimates.
- **Going forward (data collection):** Run pulse tests: 2-4 week spend changes of ±30-50%, or a geo holdout, once a year.

### 3. Too many parameters for the data — *high*

- **Evidence:** 6.12 observations per parameter (104 obs, ~17 params).
- **Why it matters:** Below ~10 per parameter, priors drive most of the answer.
- **Now (this model):** Group small channels, reduce Fourier terms, drop controls that do not move the target.
- **Going forward (data collection):** Collect geo-level data or a finer grain to add observations without adding parameters.

### 4. No distribution data in a retail/CPG model — *high*

- **Evidence:** Industry: retail.
- **Why it matters:** Store count, ACV or stock-outs move sales independently of media.
- **Now (this model):** Use a store-count or stock-availability series if any exists.
- **Going forward (data collection):** Add weekly distribution (ACV/store count) and out-of-stock rate to the data feed.

### 5. No incrementality experiments — *high*

- **Evidence:** spec.experiments is empty.
- **Why it matters:** Without one, several very different attributions fit the data equally well.
- **Now (this model):** Present results as ranges; use /mmm-experiment-plan to pick the first test.
- **Going forward (data collection):** Keep an experiment register: channel, design, dates, geos, lift, standard error, spend during test.

### 6. Unexplained shifts and spikes in the target — *high*

- **Evidence:** 1 extreme periods, e.g. ['2022-09-05'].
- **Why it matters:** Anything not in the model is pushed onto whatever channel moved at the same time.
- **Now (this model):** Identify each spike and the break; add indicator variables for the real ones.
- **Going forward (data collection):** Keep a dated event log: launches, price changes, outages, tracking changes, PR, competitor moves. It is the cheapest high-value data an MMM can have.

### 7. Strong seasonality with limited history — *nice to have*

- **Evidence:** Seasonal strength 0.967.
- **Why it matters:** When seasons and media peaks coincide, the model struggles to tell them apart.
- **Now (this model):** Use informative seasonality priors; check the decomposition by eye.
- **Going forward (data collection):** Shift some activity off-peak for a season to create contrast.

## Data collection checklist for the next refresh

- [ ] Export impressions (digital), GRPs/TRPs (TV, radio) or clicks alongside spend, from the same source and on the same date basis.
- [ ] Run pulse tests: 2-4 week spend changes of ±30-50%, or a geo holdout, once a year.
- [ ] Collect geo-level data or a finer grain to add observations without adding parameters.
- [ ] Add weekly distribution (ACV/store count) and out-of-stock rate to the data feed.
- [ ] Keep an experiment register: channel, design, dates, geos, lift, standard error, spend during test.
- [ ] Keep a dated event log: launches, price changes, outages, tracking changes, PR, competitor moves. It is the cheapest high-value data an MMM can have.
