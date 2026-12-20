# How much track history disappears when we inspect only every tenth pass?

A common simplification represents damage by a scalar that can only accumulate. A stronger version assumes that each additional pass has a smaller effect. We ask how close either rule can come to a published series of surface volumes and whether looking only after blocks of ten passes hides a violation. This evaluates the **observation schedule** on the same physical history. It cannot evaluate simulation updates between observations.

## Source and restrictions

Use only Table 9 from M. Ferenčík, Z. Dudáková, M. Kardoš, M. Sivák, K. Merganičová and J. Merganič, [Measuring Soil Surface Changes after Traffic of Various Wheeled Skidders with Close-Range Photogrammetry](https://doi.org/10.3390/f13070976), *Forests* 13, 976 (2022), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain printed decimal precision, label the three plot series by their machine names, transcribe cubic metres and convert to litres for arithmetic. Use no images in the released analysis. Check the rows against the typeset table twice, including trailing digits and the missing entry. Stop if the article and transcription cannot be reconciled.

The study records 40 unloaded passes per plot. The direction alternated. Volumes refer to the surface above a fixed elevation within each plot (§2.7). Plot areas and reference elevations differ (§3, Table 9 discussion). Do not pool volumes, compare absolute changes between plots, rank machines, equate height loss with lost mass or assume each pass imposes identical forcing. Soil redistribution, litter, routing, direction, camera error and registration could all matter. There is no untrafficked control history measured in parallel.

This is exploratory. The source describes a decreasing trend, discusses local departures in rut depth and reports a missing reconstruction. The [registration review](../SUPPLEMENT.md) predates this calculation. The table structure and summary were known before these tests. There is no independent holdout or causal claim.

## Fixed comparisons

Use pass numbers as the horizontal coordinate, including baseline 0. Keep all reported points in the dense series, skipping only missing observations (HSM at 35). Compare with 0, 10, 20, 30 and 40 from the identical series. The ten-pass grid contains every published even pass and the baseline. It therefore always ends a block in the same travel direction. As a sensitivity check also fit the odd observations alone (1, 5, 15, 25 and 35 when available), with no baseline. Thinning changes direction balance as well as spacing. Do not impute skipped passes or infer an isolated direction effect.

For each plot and grid, fit the following shape constraints on volume.

1. Nonincreasing. Net surface volume above the datum never rises with more traffic.
2. Nonincreasing and convex. Volume never rises and secant slopes from one observation to the next never decrease. Thus average loss per additional pass cannot increase. Use actual pass spacing.

Report the smallest uniform allowance δ ≥ 0, in litres per observation, for each shape. Fit every observation including baseline within the same rule. Run once on printed values and again allowing each value its own half unit of the last printed decimal before applying δ. The second case is a sensitivity check on formatting. Neither represents field uncertainty. An allowance above zero in this second case rejects compatibility with rounding alone. If the dense allowance strictly exceeds the ten-pass allowance, report the extra discrepancy hidden by thinning. Retain all equalities and all zero allowances. No new measurement threshold.

## Computation and falsification

For observations at tᵢ with initial interval [lᵢ,uᵢ], monotonicity requires lᵢ − δ ≤ uⱼ + δ for j ≤ i. Convexity additionally requires lᵢ − δ below or on the chord through uⱼ + δ and uₖ + δ at tᵢ for every j < i < k. The strongest excess divided by two, floored at zero, gives a necessary allowance. Report a deterministic maximizing pair or triple, preferring pairs and then lexicographic pass order on ties. If δ = 0 no witness is required.

Verify sufficiency independently by constructing a feasible curve. Use the running minimum of the expanded upper endpoints for the first model. For the second use the lower convex hull of the expanded upper endpoints up to their first global minimum and continue flat thereafter. Check every interval, slope and adjacent slope change in rational arithmetic. A maximizing violation and a feasible curve at the same allowance certify optimality. For context on convex fitting and lower hulls see [Durfee et al., Appendix A](https://arxiv.org/pdf/1905.02149#page=14). The fitting technique is established.

Test constant, linear, increasing, accelerating loss, an uneven grid, mixed printed precision and a missing interior observation. Check the dense allowance never falls below the thinned one, convexity never reduces the allowance, and adding a common constant to every volume has no effect. Reconcile source, independent implementation and all invariants before interpretation. Keep this study separate from the [pressure comparison](../contact/Depths.md) and the [synthetic contact experiment](../contact/README.md).

## Synthetic check before transcription

A [separate check using supporting lines](test_support.py) examines all 2,592 combinations of two four-point grids, centres at 0, 1 or 2, and interval half widths of 0 or 0.5 at each point. It finds a feasible nonincreasing convex curve at the necessary allowance in every case. It uses no field values. The later check on the measurements must still construct and verify the lower hull.
