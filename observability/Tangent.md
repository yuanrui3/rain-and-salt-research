# A geometric check on an invented vertical interaction

This independent calculation follows the [constructed vertical example](RateExample.md). It leaves the [registered comparison](RatePlan.md) unchanged. No model scores enter the derivation. The question is why a Euclidean bound can remain inconclusive even when the reference is known to be a slowly turning unit vector.

![A unit normal stays above the tie height while a shorter vector would reverse the ranking.](turn.svg)

The two curves refer to the invented vertical case below. The [figure script](turn_figure.py) draws the turn and both lower bounds. [Independent checks](test_turn_figure.py) compare every graph point to the original squared errors.

## The tangent constraint

Use cumulative allowed angular travel as the parameter t, starting at zero. Intervals with zero budget have constant normals. Start at the up vector. At t, the path is within t radians of up, its speed is at most one and its derivative lies in its tangent plane almost everywhere. Assume the total angular budget is at most π/2, as in the synthetic example.

For a nonzero vector S, let β be the smaller angle between S and either vertical direction. Orthogonal projection onto the tangent plane gives

    |S · n′(t)| ≤ ‖S‖ sin(min(π/2, β + t)).

Indeed, the angle from n(t) to the nearer of the two poles ±S/‖S‖ cannot exceed β + t by the spherical triangle inequality, and it cannot exceed π/2 by choice of the nearer pole. The projection length is the sine of that angle times ‖S‖. A zero coefficient contributes zero.

Let a and b be consecutive cumulative budgets. Set m = min(b, max(a, π/2 − β)). The integral of the right side is

    ‖S‖ [cos(β + a) − cos(β + m) + b − m].

Apply this to each suffix vector in the summation by parts and add the bounds. The result is no larger than the Euclidean sum of interval widths times suffix norms. It is exact for a single purely vertical coefficient in the downward direction. The absolute-value step can make it loose in the other direction. It can also overestimate what a single path can achieve when several successive suffixes favour different directions. This gives an upper bound on change, without a general optimality claim.

## A decision that the looser bound misses

In the invented example the difference in losses is 0.16 + 1.6(z − 1). Write A for the integrated budget of about 0.317 radians. Under a Euclidean increment bound, the putative lower endpoint is 0.16 − 1.6 A. The tangent argument instead gives 0.16 − 1.6(1 − cos A). A great circle starting from up attains this lower endpoint, and holding the normal fixed attains the true upper endpoint of 0.16. The numerical lower limits are −0.346892 and +0.080376 respectively. The tangent calculation excludes a reversal for this particular example. No change to the prescribed experiment follows.

Run `python observability/test_tangent_bound.py`. The [implementation](tangent_bound.py) evaluates the cosine difference with a product of sines for small intervals. The [tests](test_tangent_bound.py) check crossing the saturation angle, direct numerical integration, a vertical great circle and arbitrary piecewise great-circle paths.
