# Does a prediction average the same places at the same times?

**Prospective check for new comparisons.** A sensor can average an entire patch while a camera samples the patch one row at a time. Matching the frame number, outline and duration can still give the wrong comparison. This check supplements [point correspondence](README.md). It does not change existing experiments.

[Donahue, Skiles and Hammonds (2022), §3](https://tc.copernicus.org/articles/16/43/2022/) compared near-infrared estimates of liquid water in snow with dielectric measurements. They averaged 10,717 pixels over a region corresponding to the probe. During warming, probe readings fell between images taken one to three minutes apart. This is a useful precedent for matching area while recording time separately. It supplies no labels for the normal or roughness of an individual pixel. We used the published protocol only.

## A simple failure

Suppose an instrument averages two equal contributions, site A in the first second and site B in the second. A second instrument reverses their order. Both sample each site equally and both spend one second in each time window. They share no site at the same time. A signal that equals one on the first instrument's samples and zero elsewhere produces readings of one and zero.

The [soil probe calculation](Cone.md) shows why the same aim point can still give different readings of a static signal. The example assumes uniform area weights and a known cone.

## Required records

Use calibrated integer ticks on a common timeline, registered site identifiers and one physical quantity with the same units and response convention. Record a positive integer weight for each site and time interval. It specifies the contribution over that **whole** interval. Weights are normalized within each reading. A positive duration means uniform sampling over the interval. A zero duration means an instantaneous sample. Splitting a uniform exposure requires weights proportional to the new durations. Where contributions overlap they add. Combine repeated copies of the exact same interval and site before entry.

Use the [checker](sampling.py) on a complete manifest before reading outcomes. One Match represents a single source observation and every method's proposed measurement of that quantity. Keep the original source observation ID through aggregation and reuse. Record one group for all related runs of a specimen or storm family. Use fit, validation or test consistently for the whole group. Count each physical reading once even if thousands of pixels contribute. These checks cannot detect renamed copies or an entire missing source group. Verify the manifest against the acquisition log.

## Decision

The discrepancy is total variation between the normalized joint weights over sites and time. The checker adds absolute differences of point masses and integrates the absolute difference of the two sampling densities over every site, then divides by two. It uses rational arithmetic. Identical sampling scores zero and disjoint sampling scores one. A point inside a uniform exposure still has zero duration under that exposure.

* Reject invalid records, mixed quantities or clocks, repeated observations, incomplete method rosters and inconsistent group assignments.
* For direct comparison require zero discrepancy for every candidate against the reference. Report the number screened and retained by group, with every discrepancy. Keep an incomplete pair out of both sides of the paired score. Missing comparisons do not count as successes.
* A positive discrepancy describes a difference in sampling. It does not establish a difference in the measured values. Recompute predictions at the reference support if the required data exist. Otherwise withhold a direct comparison. Report any separately justified sensitivity analysis alongside the discrepancy.

This rule covers linear averages of the same observable in registered coordinates. For an intensity measurement, shade before averaging. A coarse water reading cannot validate a local normal. Timing uncertainty, depth sensitivity, calibration error, motion and within-site variation require separate bounds. Zero discrepancy checks declared weights only.

If one calibrated probe averages a bounded scalar, [bound the desired average or contrast](Band.md) as a separate sensitivity calculation. The result preserves cancellation on overlapping supports. Keep the original direct comparison decision visible.

If a fixed timing offset is uncertain, [test the allowed delays jointly](Clock.md). Two exact matches at different delays can be incompatible on the same instrument.

With a calibrated limit on how fast the observable changes at each registered site, [bound the difference in the measured average](Exposure.md). The discrepancy in sampling weights alone cannot give that rate.

The [Finse archive check](Finse.md) illustrates why counts alone cannot establish simultaneous coverage by three cameras. The [Lake Tarfala catalogue](Tarfala.md) illustrates why several observations under one date heading need separate timestamps.

## Reproduction

From the repository root run `python -B observability/test_sampling.py`. The [tests](test_sampling.py) include the reversed schedule above, equivalent exposure partitions, split leakage, duplicated labels and an exact comparison with 500 independently expanded time grids. No images or probe data are required.
