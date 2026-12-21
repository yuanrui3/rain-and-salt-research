# Checking a shared angular curve without fitting one

Two sweeps can each be monotone and still require different shapes. For example, consider the three readings (1,1,2) on one sweep and (1,2,2) on another. In a model with a common curve, different offsets and positive gains, both normalized middle values must agree. At zero tolerance the first is zero and the second is one.

Allow a relative error t below 1/3. Write the normalized middle value as (middle − first)/(last − first). Its **largest** possible value for the first sweep comes from taking the middle high and both endpoints low. Its **smallest** possible value for the second comes from taking the middle low and both endpoints high. This gives the necessary overlap condition

    2t/(1−t) ≥ 1 − 4t/(1+t).

Both intervals reach their other endpoint, respectively zero and one. Continuity then makes overlap sufficient. The least tolerance is 3 − √8, about 17.16%. A common scaling of either entire row does not change this limit. The [threshold test](test_curve.py) exercises the exact polynomial on 34 tolerances.

## A second route for any two sweeps

For each column of a sweep, raise the lower bound to the largest lower bound seen so far. Lower the upper bound to the smallest upper bound from this column to the end. Neither operation changes the set of monotone solutions. Empty intervals rule out the model. A row admitting a constant can use zero gain and leaves the other row free to set the shape.

Otherwise the two reconstructed rows must be related by a positive slope s and an intercept b. Write [L,U] and [P,Q] for their tightened intervals at a given column. A first-row value x and second-row value sx+b are possible precisely when

    P − sU ≤ b ≤ Q − sL.

For one slope and offset satisfying this at every column, choose x as the larger of L and (P−b)/s. These choices increase weakly with the column index. Since the first row cannot be constant, subtract its initial value and divide by its endpoint difference to recover the shared curve.

Eliminate b by requiring each lower bound to lie below every upper bound, allowing equality. What remains is an intersection of intervals for one positive slope. The [independent check](test_elimination.py) compares this procedure to the exact simplex solver on 1,134 short cases and 150 seven-column cases. It checks both decisions and the solver's witnesses. Pairwise agreement alone cannot certify a single curve for more rows. The full comparison requires the [joint test](Plan.md).

## Rounding a feasible solution

A feasible real-valued solution may sit exactly on the tolerance boundary. For a reading of 1 at 2% tolerance, the upper endpoint 1.02 rounds to 1.01953125 in binary16 and passes. The lower endpoint 0.98 rounds to 0.97998046875 and fails.

For nonnegative values rounded directly to nearest binary16 within the normal range, the relative error bound per factor is u = 2⁻¹¹. For a stored baseline plus the product of stored gain and curve, exact decoding gives a relative perturbation bounded by (1+u)²−1. Nonnegativity prevents cancellation. At 1% tolerance, an initial maximum relative error of 0.9% leaves room since 1.009(1+u)² < 1.01 and 0.991(1−u)² > 0.99. The same margin works at 2% and 5% using 90% of each threshold. The actual trial converts through binary64, includes possible subnormals and checks every decoded value directly. The bound only motivates that margin.
