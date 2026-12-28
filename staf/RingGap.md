# A 5% error allowance can erase the distinction in all five lamps

The [earlier certificate](RingBands.md) left 5% unresolved. Under the same synthetic model two flat surfaces at roughness 0.4 and 0.6 can give the **same five readings** with relative errors of just 4.88911% or less. There is a smaller threshold for the particular summary that averages the four ring readings and divides by the vertical reading.

| Observation retained | Relative error where a collision is attained |
|---|---:|
| Mean ring / vertical, any allowed tilt | 4.22053625% |
| All five readings, both sites flat | 4.88910056% |

These are thresholds for independent bounded errors with either sign and one unknown positive gain per site. For the complete five readings with unrestricted permitted tilt, the two rows give lower and upper bounds on the first collision, respectively.

## Exact extrema before measurement error

Use the [pair formula](RingBands.md) with p = 2/r² − 2, k = z^p and replace C by the average of C(x/z,p) and C(y/z,p). For the rougher band, C ≥ C(0,32/9) and k ≤ 1. Both equalities hold on a flat site at roughness 0.6. The minimum ratio L is approximately 0.714594326250.

For the smoother band, roughness 0.4 and (x,y) = (0.1,0) give a ratio U of approximately 0.603528466471. Every exponent interval beginning at 12 or higher in the earlier calculation has an upper bound strictly below this value. Three facts suffice for the remaining interval [10.5,12].

1. At fixed direction and exponent, increasing tilt length increases the absolute slopes and decreases k. Both changes increase the ratio, so we can set the length to 0.1.
2. At fixed length the squared slopes sum to a constant. The function of v given by C(√v,p) is convex. Indeed, the fourth derivative of f with respect to slope is positive here by the product rule for the positive linear factor and the power with p > 3. Thus C has increasing second derivative on the positive half-axis, since it is even and its fourth derivative is positive. For t > 0, tC″(t) ≥ C′(t) by integration from zero. This gives the asserted convexity by differentiation and continuity at zero. The sum of the two terms is maximized at an endpoint of the split, with one slope zero.
3. At fixed tilt, the ratio decreases as p increases in this interval. Denote the averaged C by B. The sign of the derivative is the sign of

       (0.3 + 0.5 k) ∂B/∂p + 0.3 log(z) (B − 0.8).

   All power bases are below 0.982 because (3 + 1/√99)/√10 < 0.982. Thus ∂B/∂p ≤ −0.018 B by log(u) ≤ u − 1. Also B ≥ 0.8 × 0.9⁶ > 0.42 and −log(z) ≤ 1/198 < 0.006 by integrating 1/u from 0.99 to 1 and halving. The negative term has magnitude at least 0.3 × 0.018 × 0.42, greater than the largest opposing contribution 0.3 × 0.006 × 0.8.

Hence the stated axial example attains the upper bound. The [calculation](ring_gap.py) uses rational enclosures for the extrema and compares them with the original shader. The first implementation stopped before scoring because its initial root bracket did not contain √10. The corrected search expands the bracket and checks both endpoints.

## When the readings coincide

Write F = (1 + e)/(1 − e) for a relative allowance e. Raising all ring readings and lowering the vertical reading at the smoother site multiplies its ratio by F. Reversing the signs at the rougher site divides its ratio by F. These are the largest possible changes. The first scalar collision occurs at F = √(L/U), or e = (F − 1)/(F + 1).

For two flat sites repeat the calculation with U replaced by the flat value 0.587569736113 at roughness 0.4. Each lamp in the ring now has the same reading. Keep the smoother gain at one and set the rougher gain to 1/F, approximately 0.906775813082. This matches the measured vertical readings since each unscaled vertical signal is 0.8. Equality of the two measured ratios then matches every ring lamp individually. The [output](ring-gap.txt) reports both thresholds. No measured camera noise or frequency of such errors is assumed.

[Plan](RingGapPlan.md)

[Tilting both sites](RingTilt.md) lowers the five-reading error threshold attained by a specific pair.
