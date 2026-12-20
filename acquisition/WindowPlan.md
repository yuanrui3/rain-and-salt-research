# Does the exposure ranking depend on the weather history?

The [trailing exposure replication](TrailingResults.md) showed a reversal on a single pair selected before this extension. Going from 90 to 120 seconds improved agreement with the continuous reading at closing time, but worsened agreement with the continuous average over the matching window. Does that direction recur when we vary the weather? Does it also hold for the individual images underlying the contrast?

## Fixed extension

Publish this design and the invented controls below before scoring. Keep the [same ice equations, weather, two schedules, lights and registered material sites](Plan.md). Set A to 450k seconds for integer k from 2 through 14 except 8. Set B to the remainder of 7,200 seconds. Every pair contains both AB and BA. The original equal-duration case k = 8 is a software check only. No fitting, selection, held-back evaluation cohorts or added weather draws. These 12 unevaluated histories per order are a deterministic sensitivity grid within the original synthetic family. They are not an independent sample of storms.

Keep the common C interval at 2,400 seconds with one or four steps. Continue C continuously for 120 seconds without changing the saved states. Use the instantaneous control and trailing 90 and 120 second windows at that common close. Preserve the [two continuous targets and integration rules](Trailing.md) and compare eight-bit versus continuous frost separately within each material. Shade before integration.

## Primary and control measurements

For every duration pair and material form a matrix of four rows (one AB, one BA, four AB, four BA) and 64 simultaneous intensity channels. Form each signed error matrix against the continuous closing instant and against the corresponding continuous exposure average.

* Primary outcome is RMS over channels of the signed interaction, row 3 minus row 4 minus row 1 plus row 2, numbering from one.
* Control outcome is RMS over all 256 entries before taking differences. It measures pooled branch error. A change in that statistic need not occur in all four rows.
* For each matrix, split the mean square into four orthogonal contributions from the mean, order, schedule and interaction. Each component is the mean square over channels of its signed row sum divided by four **before squaring**. The interaction contribution therefore equals primary RMS squared divided by 16.

For each outcome and target classify 120 minus 90 seconds as lower below −10⁻¹⁰, higher above 10⁻¹⁰ or tied otherwise. Report both RMS values at all three durations for each target and all four energy contributions. For each material tabulate all nine joint directions of the two targets for both outcomes, including zero counts. Count the original direction (lower at close and higher over the matching window) jointly for the two outcomes, for each alone and for neither. Report opposite reversals separately. Counterexamples defeat universality on this grid. No cutoffs for claiming typical behaviour, confidence intervals or perceptual inference.

## Stop conditions

Check [the scoring code](window_scores.py) with [invented fields](test_window_scores.py) before running. Check saturated thickness and scalar rime throughout, read independence and the original k = 8 signed interaction against the prior calculation. Locate byte thresholds analytically and independently by bisection, comparing times to 10⁻⁷ seconds. Stop for a half-code within 10⁻⁸ seconds of a sampled endpoint. Verify all integrated fields by scalar shading, clipped segments and composite Simpson integration with 32 panels. Require absolute agreement within 10⁻¹⁰. Independently verify each RMS with scalar sums and check the four contributions recover pooled mean square to 10⁻¹⁴. Withhold interpretation on failure and record the affected condition. Never drop a pair to obtain a result.
