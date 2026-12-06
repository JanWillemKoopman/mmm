# Experiment Roadmap

0 of 3 proposed tests are viable as designed. Total revenue at risk across viable tests: 0.

* Geos available: 1
* Cross-geo coefficient of variation: 0.13

An MMM without an experiment is an argument from correlation. Each test below converts one channel from an assumption into a measurement, and the ranking is by how much that conversion is worth: money at risk, times how little we currently know, times how cleanly the channel can be tested.

## 1. paid_search — time_holdout [BLOCKED]

> **Not runnable as designed.** paid_search cannot be bought by geo, so a geo design is unavailable. A time-based on/off test is the fallback, and it is much weaker: it cannot separate the switch-off from anything else that changed in the same weeks.

| | |
|---|---|
| Design | time_holdout |
| Duration | 13 periods (plus 26 pre) |
| Holdout | 100% of the channel |
| Revenue at risk | 396,265 |
| Detectable effect | 9.6% |
| Expected effect | 26.2% |
| Powered | yes |

**What we expect**

If the current model is right, holding out 100% of paid_search should reduce the outcome in treated geos by about 26.2% (implied ROAS 2.00) relative to control, over 13 periods. The design detects 9.6% or larger, so the expected effect is comfortably above the detection floor.

**What would change our mind**

A measured lift near zero (below 9.6%) would say paid_search is materially less incremental than the model believes — the model's estimate would have to come down towards the test. A lift well above 26.2% would say the model is crediting some of paid_search's effect to another channel or to the baseline, most likely one it correlates with.

**How to run it**

1. Establish 26 periods of stable pre-test history with no other planned changes.
2. Switch paid_search off nationally for 13 periods.
3. Document everything else happening in the window — promotions, competitor activity, seasonality, PR. A national on/off test has no control group, so the counterfactual is entirely an argument, and every unrecorded change weakens it.
4. Analyse against a seasonally-adjusted counterfactual (a synthetic control from unaffected products or markets is stronger than a naive pre/post).

**Risks**

* No control group: anything else that moved in the window is confounded with the test.
* A national switch-off has real revenue and brand cost, and is hard to get approved.
* Seasonality can easily exceed the effect being measured.

**How it feeds back into the model**

Feed the measured lift and its standard error into the model as a calibration constraint on paid_search — `add_lift_test_measurements` in pymc-marketing, an ROI prior in Meridian, `calibration_input` in Robyn. Refit and check that the channel's posterior moved towards the test and that the other channels' contributions did not quietly absorb the difference.

## 2. email — time_holdout [BLOCKED]

> **Not runnable as designed.** email cannot be bought by geo, so a geo design is unavailable. A time-based on/off test is the fallback, and it is much weaker: it cannot separate the switch-off from anything else that changed in the same weeks.

| | |
|---|---|
| Design | time_holdout |
| Duration | 13 periods (plus 26 pre) |
| Holdout | 100% of the channel |
| Revenue at risk | 54,919 |
| Detectable effect | 9.6% |
| Expected effect | 13.6% |
| Powered | yes |

**What we expect**

If the current model is right, holding out 100% of email should reduce the outcome in treated geos by about 13.6% (implied ROAS 7.54) relative to control, over 13 periods. The design detects 9.6% or larger, so the expected effect is above the detection floor.

**What would change our mind**

A measured lift near zero (below 9.6%) would say email is materially less incremental than the model believes — the model's estimate would have to come down towards the test. A lift well above 13.6% would say the model is crediting some of email's effect to another channel or to the baseline, most likely one it correlates with.

**How to run it**

1. Establish 26 periods of stable pre-test history with no other planned changes.
2. Switch email off nationally for 13 periods.
3. Document everything else happening in the window — promotions, competitor activity, seasonality, PR. A national on/off test has no control group, so the counterfactual is entirely an argument, and every unrecorded change weakens it.
4. Analyse against a seasonally-adjusted counterfactual (a synthetic control from unaffected products or markets is stronger than a naive pre/post).

**Risks**

* No control group: anything else that moved in the window is confounded with the test.
* A national switch-off has real revenue and brand cost, and is hard to get approved.
* Seasonality can easily exceed the effect being measured.

**How it feeds back into the model**

Feed the measured lift and its standard error into the model as a calibration constraint on email — `add_lift_test_measurements` in pymc-marketing, an ROI prior in Meridian, `calibration_input` in Robyn. Refit and check that the channel's posterior moved towards the test and that the other channels' contributions did not quietly absorb the difference.

## 3. social — time_holdout [BLOCKED]

> **Not runnable as designed.** social cannot be bought by geo, so a geo design is unavailable. A time-based on/off test is the fallback, and it is much weaker: it cannot separate the switch-off from anything else that changed in the same weeks.

| | |
|---|---|
| Design | time_holdout |
| Duration | 13 periods (plus 26 pre) |
| Holdout | 100% of the channel |
| Revenue at risk | 195,447 |
| Detectable effect | 9.6% |
| Expected effect | 22.3% |
| Powered | yes |

**What we expect**

If the current model is right, holding out 100% of social should reduce the outcome in treated geos by about 22.3% (implied ROAS 3.46) relative to control, over 13 periods. The design detects 9.6% or larger, so the expected effect is comfortably above the detection floor.

**What would change our mind**

A measured lift near zero (below 9.6%) would say social is materially less incremental than the model believes — the model's estimate would have to come down towards the test. A lift well above 22.3% would say the model is crediting some of social's effect to another channel or to the baseline, most likely one it correlates with.

**How to run it**

1. Establish 26 periods of stable pre-test history with no other planned changes.
2. Switch social off nationally for 13 periods.
3. Document everything else happening in the window — promotions, competitor activity, seasonality, PR. A national on/off test has no control group, so the counterfactual is entirely an argument, and every unrecorded change weakens it.
4. Analyse against a seasonally-adjusted counterfactual (a synthetic control from unaffected products or markets is stronger than a naive pre/post).

**Risks**

* No control group: anything else that moved in the window is confounded with the test.
* A national switch-off has real revenue and brand cost, and is hard to get approved.
* Seasonality can easily exceed the effect being measured.

**How it feeds back into the model**

Feed the measured lift and its standard error into the model as a calibration constraint on social — `add_lift_test_measurements` in pymc-marketing, an ROI prior in Meridian, `calibration_input` in Robyn. Refit and check that the channel's posterior moved towards the test and that the other channels' contributions did not quietly absorb the difference.

## Warnings

* Only 1 geos available, giving about 0 per arm. Geo designs need roughly 10 per arm to average out cross-market noise; below that the result is mostly measuring which markets happened to be picked. Consider a matched-market design or a longer window.
* 3 of 3 proposed tests cannot be run as designed: paid_search (time_holdout); email (time_holdout); social (time_holdout)

## Questions to settle before committing

* What is the maximum revenue the business will accept putting at risk, and who signs it off? Every design below trades revenue for information, and that trade is a business decision, not a modelling one.
* Is there a period in the calendar where a holdout is unacceptable (peak trading, a launch, a seasonal spike)? Test windows have to avoid those, and that usually constrains the roadmap more than statistics does.
