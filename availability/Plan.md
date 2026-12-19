# Which evidence was available when the prediction was made?

A renderer supplied with measured final frost can answer a useful question about shading while revealing little about forecasting frost. The [sand example](../SUPPLEMENT.md#591-can-equal-bulk-water-hide-a-different-surface) has the same ambiguity. Specify a metadata test before using new outcomes. No measurements, fitting or claims about existing model performance enter this check.

## Three information sets

For one example fix an issue time t and target T > t. Record both the end of the interval represented by each observation and the time its value first became available. Use one clock with integer ticks. Both limits are inclusive. An average covering the next hour remains future evidence even if its row carries the starting timestamp.

* **Forecast.** Allow observations ending and available by t. Allow a prescribed action plan or archived weather forecast for times through T if issued and available by t. Record a later revision as a new input. Never replace a forecast with the subsequently realized weather. A weather forecast and a player plan can legitimately describe the future.
* **Forced replay.** Also allow realized external forcing through T, available by T. Hold the supplied path fixed across methods. A plan can differ from its realization. Keep observations of the simulated response after t out of the inputs.
* **Endpoint rendering.** Also allow independently supplied physical state at T, available by T. A measured coverage mask or soil water level is an endpoint input even if only used to gate shading. An intermediate state observation after t would define another task. No target spectrum, image, normal or score may enter any of the three tasks.

The mask rule applies to predictor inputs. A common visibility mask used only by the scorer belongs outside the predictor graph. Select or pair examples for evaluation separately, declare any conditioning on realized outcomes and keep a count of excluded examples.

## Derived features and grouping

Trace every submitted feature to declared sources. A generated estimate for T can be a valid forecast if all of its evidence was available at t. Classify by the most restrictive ancestor, regardless of the feature name, export time or sign of its coefficient. Duplicate identifiers, absent dependencies, unknown kinds and cycles must fail. Reject a claimed task that needs stronger evidence. Keep both intervention branches, all schedules, sites and views of a physical history together. For the transfer test reject reuse of a tray, source event family or camera path across partitions. Do not count distinct frames as independent samples.

## Verification before use

Use invented metadata only. Check all time boundaries against a separate explicit eligibility enumeration. Compare arbitrary small acyclic feature graphs with direct expansion of their source sets. Include irrelevant records outside the submitted graph, delayed observations, revisions, a forecast for a future interval, realized forcing, a final mask hidden in a derived feature, a target-derived proxy and split violations. Verify that adding a dependency cannot weaken the required task. Record failures.

A pass verifies the declared lineage only. It cannot discover a missing dependency, certify that a measurement is independent or establish that a model implementation obeyed the declaration. Check actual input reads, fitting data, preprocessing, cache keys and pairing rules separately before a forecast claim. Earlier fixed-mask or known-weather comparisons retain their original scope.
