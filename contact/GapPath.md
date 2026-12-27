# When can two integer signals give identical readings?

Let x and y be integer code sequences on the same range. Each world adds its own integer error, bounded in magnitude by R and changing by at most D between adjacent readings. The initial errors are free within those bounds. We require the common reading to remain in range without saturation. Write g = y − x, and assume R and D are nonnegative integers.

**A common transcript exists exactly when every gap has magnitude at most 2R and every successive gap change has magnitude at most 2D.** Necessity follows because the error difference equals g. For sufficiency, return the floor of (x + y)/2 at each step. This stays between the original readings, even at a range boundary. The two errors are floor(g/2) and −ceil(g/2). Each magnitude is at most ceil(|g|/2), and each change is bounded by ceil(|Δg|/2).

The same construction minimizes both costs in the [path study](AnchorBias.md). Every nonzero gap change forces at least one error to change, and the floor midpoint changes neither error when the gap stays the same. For a positive gap change the first error can only increase and the second can only decrease. The opposite holds for negative changes. The sum of absolute error changes therefore equals the total variation of g, attaining the triangle-inequality lower bound.

For a single pair already satisfying the magnitude bound, some ordering of the calibrations separates it exactly when the largest gap minus the smallest exceeds 2D. If both extremes are calibration readings, place them consecutively. If one is the target, place the other immediately before it. This respects the target-last restriction. Different pairs may require different adjacencies, so the argument alone does not supply a simultaneous order.

## Checks

We compared the criterion and both costs against exhaustive common-output enumeration for 69,904 ordered input pairs at each of nine (R, D) settings. All 629,136 cases agreed. For example, with R = D = 1, 25,806 pairs admitted a common transcript. With the same magnitude bound and constant errors only 640 did.

The three [calibration gap series](AnchorOrder.md) also agreed across 18 orders and three step limits. We used the recorded gaps on interior codes, preserving the error options without boundary effects. See the [protocol](GapPathPlan.md), [verification](gap_path.py) and [counts](gap-path.txt).
