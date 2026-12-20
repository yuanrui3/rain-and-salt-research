# A single interpolation with the smallest worst error

Suppose a trail simulation saves an interval of possible volumes every ten passes. A later replay may request any intermediate point on a fixed list. To keep the animation consistent we must choose one history that obeys the model at all those points. What is the least worst-case error if the only information is that the true history also obeys the same model and saved intervals?

## Statement

Take finitely many distinct times, with a closed bounded interval at each saved time and a nonempty list of query times strictly between the outer saves. Assume at least one nonincreasing curve satisfies all saves. If we also require convexity, assume feasibility under that rule. Linear interpolation suffices between consecutive times. At each query i, let [Lᵢ,Hᵢ] be the range permitted by the saves alone. Both extrema are attained because the feasible vectors form a closed bounded set.

The minimum worst-case absolute error over queries and histories is

    R = maxᵢ (Hᵢ − Lᵢ) / 2.

The lower bound follows from the two possible values at a widest query. The issue is whether one feasible curve attains the bound for every query. The separate interval midpoints need not work.

## Construction and proof

Keep the saved intervals unchanged. At every query impose the interval [Hᵢ − R, Lᵢ + R]. Any curve inside all these bands guarantees error at most R.

Use the [pair and chord test](../traffic/Plan.md) on intervals. Every lower bound must lie below or on each earlier upper bound. For convexity, it must also lie below or on each chord between upper bounds on either side. These conditions suffice. The greatest feasible curve follows the running minimum of upper bounds for monotonicity alone. For convexity take the lower convex hull of the upper bounds up to their first minimum, then continue flat. This construction uses the actual time coordinates.

* **Lower bound at a save.** A pair or chord uses at most two query upper bounds. If there are two, average a feasible history minimizing the first query with one minimizing the second. At either query the average is at most (Lᵢ + Hᵢ)/2 ≤ Lᵢ + R. This average also satisfies the save. With just one query use its minimizing history alone. With none use any feasible history.
* **Lower bound at a query.** Take a history attaining Hᵢ there and subtract R everywhere. Its shape is unchanged. It meets this lower bound and respects every upper bound, since Hⱼ − R ≤ Lⱼ + R at each query. Other lower bounds need not hold for this individual test.

Each inequality now has a witness. Sufficiency gives one common curve. We select the greatest such curve. This argument uses the fact that each inequality has at most two upper endpoints. It does not cover arbitrary spatial or dynamical constraints.

## Why a pointwise midpoint can fail

Save [0,2] at times 0 and 8 and [1,2] at time 4. With convexity and monotonicity the ranges at 1, 3 and 6 are [1,2], [1,2] and [1/2,2]. The midpoints 1.5, 1.5 and 1.25 imply a flat segment followed by a decline. That violates convexity. A constant 1.25 fits every save and has worst error 0.75, exactly R. The lower value 0.5 at time 6 is attained by the straight line from 2 to 0. The upper value 2 throughout is attained by a constant.

## Getting the ranges

Insert a single unknown value at the query. Each pair or chord involving that value supplies a linear upper or lower bound. Intersect those bounds. Sufficiency ensures both endpoints extend to feasible curves. Adding the other query times without constraining them cannot change this range, since any segment can be subdivided.

## Exact checks

Run `python -B return-grid/test_centre.py`. The [implementation](centre.py) imposes the pair and chord conditions. An [independent check](test_centre.py) uses supporting lines of nonpositive slope for convexity, or running minima for monotonicity alone. It tests 432 invented interval and shape combinations on an irregular grid. Of these, 398 admit a history. For each feasible case it checks both ends of every query range, values one millionth outside them, the selected curve, its radius and the midpoint decision. It also checks that infeasible saves are rejected.

A separate control fixes the volume at 2 at time 0 and 0 at time 4. Return readings 0 at time 1 and 1/2 at time 3 are each possible on their own. Together they require an extra radius of 1/4 under monotonicity and 3/8 with convexity. The latter follows because the value at time 3 can be at most one third of the value at time 1. No field observations enter these tests.

The [measurement plan](Plan.md) treats the rule as a conditional error guarantee. If the actual process breaches the assumed shape, a measured discrepancy can exceed R. A camera image or a real deformation field cannot be reconstructed from volume alone.
