# How much does repeated state constrain a missing reference?

The [cap example](Hidden.md) shows that equal inputs can matter if a missing reference must be a deterministic function of those inputs. The [earlier site study](../sensitivity/Sites.md) exchanged known reference traces between probes. Here a trace is entirely missing. Can equality of repeated state at a registered site alone protect a ranking of two material approximations?

This is a retrospective sensitivity analysis on previously inspected synthetic training nights. Earlier lighting and transfer scores are known. Fix this comparison and its tests before computing the new losses or deletion thresholds. No new nights or held-out groups. No claim of physical accuracy.

## One narrow comparison

Use all 512 training nights in [the action interaction](../interaction/contrast.py) and its original fixed four surface phases and 64 sites per phase. Compare the neural minus table material only with reference replay states, following [the earlier setup](../sensitivity/transfer.py). Use the two-second replay as primary and ten-second replay as a separate numerical check. Do not average the two. Reuse the original table fit, neural weights, UVs, phase seeds and full coverage setting. No forecasting, lighting, per-night rescaling, model selection or retraining.

Form the signed weather-by-action interaction with signs (−1,+1,+1,−1) in the original two-by-two order. Compute the mean over nights and sites of squared Euclidean error on the three normal components. The secondary outcome is squared error of the roughness interaction. Subtract table error from neural error. Keep a common denominator of 512 × 64 even when reference evidence is missing. Report both original losses and their difference. A positive difference favours the table. Classify differences within 10⁻¹² of zero as a numerical tie.

## What information is allowed

One missing trace removes the four reference outputs throughout all 128 nights for a single (phase, probe) combination. Its predictions, registration, phase and four reference frost inputs per night remain available. There are 256 possible lost traces. Allow the adversary to choose the subset that most affects a ranking. This models an incomplete material export with a complete state record. It does not model missing state or actual occlusion frequencies.

Compare these two admissible sets, using the same missing trace definition.

1. **Independent.** A hidden cell may contain any unit normal with nonnegative z and any roughness in [0,1], independently of other cells. Each completion must be shared across the two models.
2. **Repeated state.** At the same phase and site, require identical hidden reference outputs when the actual reference frost inputs are exactly equal, including across histories, actions and nights. Use exact numeric equality without rounding or binning. The original [surface computation](../coupled/run.py) feeds the same coordinate, seed and coverage to the same reference function. Verify equality of the resulting reference outputs to 10⁻¹² first. No equality is imposed across different sites or different input values. This set does not impose smoothness or the actual material equation. It bounds the consequences of knowing only a few facts about the reference.

For each phase report the number of distinct reference inputs among its 512 endpoint occurrences and the largest multiplicity. No missing value may be inferred from a model's prediction. The exercise assumes an evaluator without access to the function itself. The known function is used to establish a complete baseline and validate the assumptions.

## Primary question and checks

For each step, channel and admissible set, report the exact lower and upper attainable loss differences after losing at most one trace, and the minimum number of traces that can erase a strict preference. Report zero for an existing tie and unavailable if all 256 cannot erase it. Report endpoints for all traces missing as a check. Choose extrema independently for each comparison.

Expand squared-error differences before optimizing. At each site sum the signed coefficients for every repeated unknown before applying the [cap or interval bound](Hidden.md). Subtract the original site's contribution to get the attainable gain and loss. Sort gains toward a tie in descending order, breaking ties by phase then probe. Distinct traces have disjoint unknowns. Therefore the largest possible movement with a given budget is the sum of the largest nonnegative gains up to that budget. The original reference is admissible, so every site's interval must contain its baseline. The repeated-state interval must lie within the independent interval for each site.

Check direct signed subtraction against a tensor contraction and the two complete losses against an independent branch-level computation. Check unit lengths, upper hemisphere, scalar bounds, repeated input consistency and containment. Construct and rescore feasible endpoint assignments through the original squared loss for both extrema and the first budget erasing preference and its predecessor when applicable. Verify sorted gains against an independent cardinality recurrence. Check trace selection by exhaustive enumeration on small invented data. Require absolute agreement within 10⁻¹², crossing classifications reproduced on direct rescoring and no reversed nesting. Withhold the affected conclusion on a failed check. Separately report numerical ties and never present a tie as a reversal.

Run `python observability/test_trace.py` for the [invented checks](test_trace.py). The tests enumerate 32,768 subsets across 1,024 five-site gain vectors, verify ties and exercise a repeated scalar reference. These are checks of the proposed analysis. They do not determine how well either fitted model performs.
