# What does one patch reading constrain?

**Sensitivity calculation for a bounded scalar.** An area average cannot verify each point beneath a sensor. It can still constrain how different two smaller regions were. This note supplements the [strict comparison rule](Sampling.md). A bound does not turn a mismatched reading into a direct score.

## Assumptions and target

Normalize the physical quantity to [0, 1] using known limits fixed in advance. Assume one calibrated linear probe on a single run, surface and time base. Its average is known to lie in [l, u]. The band must come from independent calibration. Specify all sampling weights jointly over registered sites and times. The only restrictions on field values are the unit range and the one measured band. Values at different sites or times can vary freely.

Let r be the probe weights, p the desired weights, and q an optional second set of desired weights on the same field. All three integrate to one. To compare two predictions, fix their common target support before opening the measurement. The target is either a single average with coefficients c = p or a difference of averages with c = p − q. For a difference, overlapping parts share the same field value. Two counterfactual runs generally do not share those values. Do not use the same-field contrast for them.

Split each site's timeline at all interval boundaries. Keep instantaneous readings separate. Every sampling density is constant within each positive-duration piece. The unknown x on a piece can therefore be its mean, and any vector of means in the unit cube can be realized by a piecewise constant field with separately assigned point values.

## Exact bounds

Maximize the sum of cᵢ xᵢ subject to l ≤ Σ rᵢ xᵢ ≤ u and 0 ≤ xᵢ ≤ 1.

* Where rᵢ = 0, set xᵢ to one for positive coefficients and zero otherwise.
* For rᵢ > 0, sort by descending cᵢ / rᵢ. Choose the total mass as the probe mass of all strictly positive coefficients clipped to [l, u]. Fill in order until that mass is exhausted, splitting the last piece if necessary.
* Negate the coefficients and repeat for the minimum.

At any fixed mass, shifting probe mass from a smaller ratio to a larger one never decreases the objective. The resulting optimal value increases through the positive ratios, stays constant across any zeros and then decreases. This proves the choice of total mass and both endpoints. Every intermediate value is attainable by mixing the two feasible fields. This is the fractional knapsack argument applied to the declared supports.

## Checks and limits

For a probe averaging two equally weighted sites, an exact mean of 1/10 constrains either point to [0, 1/5] and their difference to [−1/5, 1/5]. If p and q are identical, the difference must be zero even if the corresponding average is completely unknown. Separate intervals for each average lose that cancellation.

For a timing example, average a signal over three seconds and suppose the result is at most 1/6. Compare the average over the first two seconds with the average over the last two. Their common middle second cancels. At most half a second of unit signal fits under the probe constraint. Putting it all in the first second gives the largest difference of 1/4. The full range is [−1/4, 1/4], compared with [−1/2, 1/2] without the reading. These are exact arithmetic examples for idealized signals.

Without a probe constraint, the largest possible difference between p and q is their total variation distance. This gives an independent consistency check for the sampling discrepancy. The bound can remain wide even for nearly simultaneous measurements when no rate of change has been established. An unknown sampling kernel, a nonlinear sensor, a different physical quantity or multiple simultaneous constraints require other analyses.

[Implementation](band.py) · [Independent checks](test_band.py). From the repository root run `python -B observability/test_band.py`. The tests compare both kinds of target against vertex enumeration on 120 invented sets of supports, expanding each interval into unit time bins. They also use rational hand checks for disjoint points and overlapping windows. There are no model outputs or experimental measurements.
