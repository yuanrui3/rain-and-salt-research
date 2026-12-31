# The opposite decisions rely on a narrow soil margin

The [sliding-window example](Continuous.md) shows what can be lost by summarizing weather trajectories. The example's **two decisions are also sensitive to about 0.1 mm of error in the starting stock**. Both properties matter. Preserving the entire forecast cannot guarantee that an uncertain land state is adequate for this particular threshold.

This [sensitivity check](StockPlan.md) keeps the original cutoff. The hourly withdrawal below is a controlled modification of the mathematical example. No real measurement accuracy, soil threshold or evaporation rate is assumed.

## Can the initial stock be reached?

The required initial soil excess is X = 50.4 mm. This exceeds the specified weather-initialization ceiling of 45.9 mm. In the reduced model it can arise later. Starting at that ceiling, prescribe hourly point rates 0, h, 0 mm/h over the two preceding hours. Linear interpolation gives h/2 mm in each hour. For r = exp(−1/48) choose

    h = 2(X − 45.9 r²)/(r² + r) ≈ 6.5751544 mm/h.

Even before recharge the sum of the starting excess and both inputs is below C = 59.4 mm. Neither cap binds. The final excess is exactly X and the last rate is zero, matching the first knot of the seven-hour example. This is a possible common prefix under the reduced equations, without assuming a matching observed history or an actual model initialization.

## Exact sensitivity region

Let the starting excess be X + η with |η| ≤ e ≤ 0.2 mm. After capping each hour's incoming water and before recharge, remove wⱼ mm with 0 ≤ wⱼ ≤ l ≤ 0.03. Use the same r. Where no cap is reached, the modified final excess differs from the original by

    r⁷ η − ∑ⱼ r^(8−j) wⱼ,     j = 1,…,7.

Write S = r + r² + … + r⁷. The two single pulses at hours three and four give unperturbed final soil amounts of approximately 127.35585 and 127.52837 mm, including the 75.6 mm below the recharge threshold. The prescribed cutoff is their midpoint. The distance on either side is

    M = (9/4) r³ (1 − r²) ≈ 0.0862604 mm.

For the two decisions to remain unchanged for **every** allowed disturbance, the exact conditions within the stated box are

    r⁷ e < M     and     r⁷ e + S l ≤ M.

The earlier inner pulse belongs to A and currently fails. With a positive perturbation and no withdrawal it qualifies at equality because the cutoff is inclusive. Its additional 1/7 mass switches A from home to trip. The later inner pulse belongs to B and currently succeeds. With a negative perturbation and maximum withdrawal in every hour it fails only strictly beyond its margin. Losing it switches B from trip to home. The common last pulse is wetter than either one under the same disturbance. Under both inequalities it remains a success even at its own worst disturbance. All other supported cases fail on runoff. This proves sufficiency and supplies a violating case whenever either condition fails.

| Assumption | Breakpoint | At equality |
|---|---:|---|
| No withdrawal, vary initial error bound | M/r⁷ ≈ 0.0998036 mm | A can switch |
| Exact start, vary maximum hourly removal | M/S ≈ 0.0133822 mm per step | Both protected |
| Initial error bounded by 0.05 mm | (M−0.05r⁷)/S ≈ 0.0066779 mm per step | Both protected |

The endpoint rules apply to the exact expressions, before rounding. These are worst-case statements, not an assumed error distribution. Holding both the estimated and true stock fixed at the same incorrect value would not reveal this sensitivity.

## Why the caps do not undo the calculation

With one pulse the two successive 4.5 mm inputs are largest relative to headroom when the first one arrives immediately, η = 0.2 and no water is removed. Even the second pre-recharge value r(X + 0.2 + 4.5) + 4.5 stays below C. Earlier dry hours only increase headroom. Throughout the box, excess is positive even without precipitation by the lower bound r⁷(X−0.2)−7×0.03.

With two or more pulses the intake rate ceiling remains inactive. At most 9 + 0.2 mm of space is available initially. Only the first six withdrawals and recharge increments can make additional room. Thus cumulative runoff is at least

    18 − (9 + 0.2) − 6 [0.03 + (1−r)C] > 1 mm.

[Scalar checks](check_stock.py) enclose the values with rational bounds. An empirical test would need to quantify both the initial-state error and the validity of the assumed transfer law. A sharp constructed decision reversal does not imply useful biological precision.
