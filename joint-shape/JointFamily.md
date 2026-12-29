# When separate angular checks and a common correction disagree

This constructed example extends the [single five-node check](Plan.md). It adds no specimens. The nodes 0 through 4 are mathematical test inputs. They do not represent five measured azimuths.

For any t > 0 take readings (t,t,t,t+1,t+2) at 0,1,2,3,4. The smallest **separate** tolerance is S = 1/(8t+3). The **joint** tolerance is R = 1/(7t+3). The two decisions differ at a fixed tolerance τ precisely when

    0 < τ < 1/3   and   (1/τ − 3)/8 ≤ t < (1/τ − 3)/7.

The left endpoint passes the separate check by equality. The right endpoint passes the joint check by equality. For example at 1% the interval is [97/8,97/7). At t = 13 the separate bound is 1/107 and the joint bound is 1/94. This reversal is synthetic. The [measured comparisons](Results.md) found no decision change at 1%, 2% or 5%.

## Separate inequalities

Adding t to all readings leaves every positive-order divided difference unchanged. The first differences are 0,0,1,1 and the second differences are nonnegative, including on nonconsecutive subsets by monotonicity of the secant slopes. Among the five third-order differences only subsets 0234 and 1234 are negative. The fourth-order difference is negative too. Dividing each deficit by the absolute barycentric sum weighted by the readings gives respectively 1/(9t+7), 1/(8t+5) and 1/(8t+3). The last dominates.

## One common correction

Write D=7t+3. Multiply each reading by 1−1/D except at indices 2 and 4, where the factor is 1+1/D. The corrected values have Newton coefficients

    (t(1−1/D), 0, t/D, (t+2)/(6D), 0).

They are nonnegative, hence every required grid inequality holds. For a lower bound take the signed linear functional with weights (3,0,−6,4,−1). On the five Newton basis columns its values are (0,−4,0,0,−24), so no feasible corrected vector can give a positive value. The observed value is 2. A relative change of at most r in each reading can lower it by at most 2Dr. Consequently r ≥ 1/D, matching the explicit correction.

The gap R−S equals t/((7t+3)(8t+3)). Its derivative has the sign of 9−56t². The largest gap occurs at t=3/√56. Both limits, as t decreases to zero and as it grows without bound, are zero. These statements concern the grid inequalities, without any claim that a physical material realizes the corrected curve.
