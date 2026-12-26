# Absolute contrast at a fixed input tolerance

The [proportional factor](Scalar.md) can diverge at a rounding boundary. A different question remains answerable there. If each of the four inputs may move by at most r, how large can the absolute contrast become? This is a coordinatewise tolerance. It changes the constraint from an RMS budget.

For each history h fix an anchor x in [0,1] and a scalar decoder table F with codes 0 through N. Both schedules start at x and share F. Clamp the input interval to [0,1] and apply q(t) = floor(Nt + 1/2) to each endpoint. Every integer from the lower endpoint code through the upper endpoint code is attainable. Indeed q is monotone and jumps by one. Using the actual rounded endpoints matters because a code interval generally excludes its right endpoint.

Let Rₕ be the largest table value in this inclusive code range minus the smallest. Inspect all the intervening codes because the decoder can be nonmonotone. The largest absolute change in the difference of schedule contrasts between histories is exactly

    R₁ + R₂.

Each schedule difference is bounded by its history's range and both differences start at zero. Put the two schedules at a maximizer and a minimizer in one history, then reverse the ordering in the other. Independent choices attain the sum. A shared weather error can couple the inputs, in which case the same sum is still an upper bound but may be unattainable.

For the two-code table (0,1), anchor 1/2 and radius zero, only code 1 is available. Every positive radius admits both codes. For anchor 3/4 and radius 1/4 the lower endpoint is 1/2, so only code 1 is available. For anchor 1/4 with the same radius both codes are available. This distinction disappears if every code interval is treated as closed.

Run `python scope/test_radius_bound.py`. It checks [the range calculation](radius_bound.py) against direct four-cell enumeration on 2,197 invented cases with different nonmonotone tables and checks four boundary cases. These calculations do not estimate observed weather error, material visibility or the probability of extreme changes.

## A common error within each schedule

Consider [the common shift problem](../penalties/Curvature.md) with one scalar offset δ per schedule, applied to both histories before clipping to [0,1]. The two schedules can choose their offsets independently in [−r,r]. Let D(δ) be the decoded first history minus the decoded second history at that offset. The exact largest absolute contrast is max D − min D. The two schedules can select the two extrema. This cannot exceed R₁ + R₂ because each of the four clipped changes is at most r in magnitude.

It suffices to evaluate D at −r, r and the in-range offsets (k + 1/2)/N − x for each history and k from 0 to N−1. Between these events both codes are constant. At each event all tied codes take their right-hand values together. A maximum or minimum reached only at the closed upper endpoint still counts. The test checks all 2,197 cases again by intersecting code preimages in offset space, including the clipping tails.

For identical tables and anchors the common error gives zero contrast even when the independent range is positive. A common error can also produce the full independent range. For two copies of the table (0,1) with anchors 1/4 and 3/4 and r = 1/4, only the first history can switch codes. Both bounds equal one.

The [alignment protocol](OffsetPlan.md) holds the starting codes and reachable code sets fixed while shifting the second history within its code.

In the [calibration results](OffsetResults.md), alignment cut the worst contrast by at least half relative to the mean of the two staggered maxima in 87 of 96 neural cases. Five of the nine misses occurred at the widest code separation (38, 242). The analytic control passed in 86 cases and the base in all 96. This reduction can occur with a linear decoder. A printed zero in the base ratios means zero at six decimal places.

The [independent report check](test_offset_report.py) samples all nine quarter-code offsets from −1 through 1. Every transition falls on this grid, so it covers every attainable pair, including the values at tied thresholds. It checks each ratio summary and count against the printed report.

The [pond feasibility protocol](CompatibilityPlan.md) asks whether a common shift could account for the two observed late codes when the continuous early inputs are known.

The [pond replay](CompatibilityResults.md) met the compatibility criterion. [The interpretation and controls](CompatibilityGuide.md) explain why the same four bytes can support opposite decisions when the starting precision changes.
