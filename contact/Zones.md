# Can exact totals hide a local change after drying?

## Question fixed before scoring

The [uniform-loss experiment](ReturnResults.md) used one unknown drying amount for the whole surface. An exact reading at the deepest site identified it. Here two parts of the surface can dry differently. Suppose we know exactly where film remains and even the total remaining film. Do those observations determine the **local effect of the stamp**? Can a discrete simulator appear to resolve an ambiguity that remains with continuously varying loss?

This follow-up varies only the loss field. It tests identifiability of a synthetic physical state. No new action data, parameter search or material model enters it.

## Inputs

Use the same 221 equally weighted sites, stamp, omission, wash and 8-second starting fields as in the [earlier design](ReturnPlan.md). Return at 12 seconds. Use the original wash boundary to fix two zones, x ≤ 0 and x > 0. Each zone loses its own amount, shared across its sites and both branches. Write u and v for the amounts in units of 1/256 mm, each ranging independently from 0 through 96. Clip film at zero. Use both the integer grid and the entire continuous square. Keep the end faces and corners.

The target is the vector of stamped minus unstamped thicknesses in mm over all sites. Compare the following observations, keeping both complete returned masks in every case.

1. Masks alone.
2. Masks and the exact sum of stamped thickness over the entire grid.
3. Masks and both exact branch sums. This is the primary test. The unstamped observation is privileged counterfactual information.
4. Masks and the exact stamped depth at the single deepest starting site from the earlier study.
5. Masks and one such depth in each zone. Break starting-depth ties by lexicographic (x, y) in centimetres.

All sums weight sites equally. They are proportional to volume for equal-area cells. We do not simulate transport between zones or impose an independent atmospheric water budget. No rounding of the totals is allowed. The controls isolate what is lost by measuring the surface as a whole.

## Comparison within a fixed mask

Partition each loss axis at every distinct starting depth on either branch within its zone. Use positive film as the wet criterion, so breakpoints belong to the interval on their right. Include a final singleton if the maximum loss changes the mask. Do not split a constant-mask interval gratuitously. Verify that each rectangle has a distinct pair of masks. Sites on a branch are wet for losses strictly below their own starting depth.

Within one rectangle, each measured total has slope equal to minus its two wet-site counts. An individual depth contributes a unit row on the appropriate axis when wet and zero otherwise, with the same negative sign. A difference between loss vectors preserves observations exactly when it lies in the null space of these rows.

Let e and f count sites where the branch masks differ in each zone. For two feasible losses in the rectangle whose difference is (a, b), the squared RMS distance between the two signed film effects in mm is

    (e a² + f b²) / (221 × 256²).

Indeed, a site wet on both branches loses the same amount twice in the subtraction, while a site wet on just one branch contributes one squared loss difference. No absolute endpoint score may substitute for this signed distance.

## Frozen decisions and checks

For each observation, report the number of ambiguous mask rectangles in both domains, including counts by dimension. A rectangle is ambiguous if at least two states in it have exactly the same observations and different signed film vectors. Also report the number that appear unambiguous on the integer grid but are ambiguous continuously. Classify by exact arithmetic, with no tolerance. The primary sufficiency claim fails if even one continuous rectangle is ambiguous under both sums. Report the result even if there are no such rectangles.

Report the maximum squared separation on the integer grid and the supremum on the continuous square for each observation, then give their square roots and half distances in mm. Half the separation lower-bounds the worst-case RMS error of a deterministic estimator. Do not treat open ends as attained. For each positive global bound give a pair realizing the discrete maximum or half the continuous supremum in distance, selecting the lexicographically first maximizing rectangle by lower corner. Provide a second continuous example from the first rectangle with a discrepancy between grid and continuum when available. Report no witness for zero. Keep diagnoses specific to the grid and the two-zone assumption.

Before computing study outcomes, publish this plan and test the calculation on invented boxes with rank zero, one and two, an inactive axis, zero effect, a clipped endpoint and an integer spacing too coarse to expose a continuous ambiguity. Enumerate all 9,409 integer loss pairs independently using the scalar event rules, grouping by the actual observed masks and readings. Verify maximum distances and ambiguity flags in each rectangle. Check that the equal-loss diagonal reproduces the uniform-loss films at every site. For the continuous calculation use two methods, such as a primitive null direction and intersection of the observation constraints with the closed difference box. Check each witness in the original clipped fields using exact rational arithmetic, including endpoint membership and observation equality. Stop interpretation on a mismatch. No real-weather frequency, visual realism or learned advantage is implied.
