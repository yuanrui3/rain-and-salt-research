# Why perfect timing consistency would still leave a gap

Suppose we could make the early and late predictions agree by replacing both with their midpoint. **Even then, in all 64 combinations of feature draw and training partition, both fitted models would still have larger mean absolute thickness contrast error than the uncorrected solver.** The error that remains at the midpoint already exceeds the coarse solver’s full error of 0.00032035 mm.

![Mean midpoint errors range from 1.220 to 1.744 micrometres across both weights. The coarse solver error is 0.320 micrometres.](midpoint.svg)

This comparison concerns the wet-first minus dry-first difference in ice thickness across the same 164 synthetic pairs as the [feature sweep](FeatureDraw.md). It uses the ten-second replay as the reference and leaves the fitted predictions unchanged.

## An exact split for two schedules

For one pair, let x and y be the signed errors of the contrast under the two schedules. Write m = |x+y|/2 for the distance from the midpoint to the reference and h = |x−y|/2 for half the separation. Then

    (|x| + |y|)/2 = max(m, h).

When both errors have the same sign, their absolute values add to |x+y|. With opposite signs they add to |x−y|. So moving predictions closer together at a fixed midpoint helps only while they straddle the reference. For example, errors of 1 and 3 have the same average absolute error as two errors of 2.

To compare the higher and lower interaction weights we change m and h one at a time, evaluate the maximum after each change, and average the two replacement orders. We do this separately for every pair before averaging. The contributions sum to the observed error change. These substitutions are arithmetic comparisons and need not be physically achievable. Mean half separation also differs from the root mean square drift in the main study.

## The original increase was unusual in this grid

In the original fit the midpoint contribution was +0.000001372 mm and the separation contribution was −0.000000088 mm. The sum was positive. The original fit is excluded from the counts below.

| Effect of higher weight | Combinations | Midpoint helped | Separation helped | Contributions opposed | Larger absolute contribution from midpoint |
|---|---:|---:|---:|---:|---:|
| Lower error | 60 | 53 | 60 | 7 | 44 |
| Higher error | 4 | 0 | 4 | 4 | 4 |

In seven combinations a smaller separation more than offset a harmful midpoint contribution. In the four increases it could not. No magnitudes tied within 10⁻⁹ mm. Mean midpoint distance fell in 56 combinations even though the midpoint contribution helped in only 53. The maximum in the identity gives some midpoint changes no weight.

The [analysis plan](MidpointPlan.md) followed inspection of the full errors. The [table](midpoint.txt) records each comparison in mm. Run `python -B midpoint.py` to regenerate it and `python -B test_midpoint.py` to check the rounded results. This addresses a fixed-midpoint correction only. The [registered shading comparison](VectorGap.md) extends the bound to normal vectors and shows why the scalar identity fails for them. A different method could move both the midpoint and the separation. These counts do not estimate performance on new weather.
