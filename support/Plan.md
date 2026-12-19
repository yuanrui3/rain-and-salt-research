# Does the contrast change at the same points?

19 December 2026. Exploratory decomposition of the [constructed footprint](../footprint/README.md). The earlier means and counts at 8 and 10 seconds are known. Fix this diagnostic before computing the individual contributions. Reuse that open fixture and frozen material only. No new storms, fits, controls selected from outcomes, camera measurements or held-out comparisons.

For each time, take the wash-first minus stamp-first contrast at each of 221 fixed anchors. Report signed thickness difference over all anchors and, on points with positive film in both branches, absolute thickness contrast, absolute roughness contrast and the length of the difference of unit normal vectors. Fix eligibility from the direct scalar spatial reference. The plane has full visibility. Require the same anchor inventory at each time. A missing or nonfinite candidate at any eligible point withholds that aggregate. Do not shrink the reference set.

Let A and B be the reference sets at 8 and 10 seconds. Let C be their intersection. Use one equal weight per position. For each measure decompose the difference of the two reported means as

    mean_B(late) − mean_A(early)
      = [mean_C(early) − mean_A(early)]
      + [mean_C(late) − mean_C(early)]
      + [mean_B(late) − mean_C(late)].

The terms describe removing exits at the early time, change on the same sites and adding entrants at the late time. This identity is descriptive. It does not identify causation. Check the first and third terms independently using the exit and entry stratum means and fractions, and the middle term as the mean of pointwise differences. Report the counts of positive, negative and unchanged within-site changes using 1e−12 as a numerical tolerance. The original means must reproduce to their printed precision. Empty endpoints and disjoint sets give no decomposition. If extrema have opposite directions, report both. No uncertainty interval over dependent locations.

Test an invented example with entries and exits, constant scores, time reversal, disjoint sets, loss of an eligible measurement and nonfinite observations. Check the transition to complete release at 14 seconds and the subsequent 16-second eviction. Require exact reference agreement for every time and all four subdivisions. Keep state measurements available when film disappears. No human visibility or motion claim.
