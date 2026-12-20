# How much can the shutter change a measurement?

An instantaneous sample at the centre of an exposure and the average over that exposure have [sampling discrepancy](Sampling.md) one. One sampling rule assigns all its mass to a point and the other assigns zero there. This does not imply a large change in brightness. An independently calibrated limit on how fast the site can change gives a different answer.

## A camera and a prediction

Suppose a camera averages a scalar over ticks −2 to 2 and reports 5. The prediction concerns one instant at the same site, within one tick of zero. Assume the signal changes by at most 0.1 units per tick. At the nominal centre the largest measurement difference is 0.1. At either extreme of the clock interval it is 0.125. For a fixed instant the bound is the rate times the mean absolute time to that instant. A V-shaped signal with that slope attains it.

The instantaneous target therefore lies between 4.875 and 5.125. At every allowed target, predicting 5 beats predicting 6 by 0.75 to 1 in absolute error. The two predictions face the same target. All numbers are invented. This is a sensitivity calculation and the [direct comparison](Sampling.md) still fails.

## Conditions

Use the same calibrated scalar and units, with known linear exposure weights on fixed registered sites. Assume a rate bound Lᵢ at each site throughout all possible sampling windows **and the intervening time**. Allow independent site signals with arbitrary constant levels. Under these assumptions the following bounds are sharp. A physical range limit, shared spatial constraints or multiple measurements can make them conservative. Use the [bounded scalar calculation](Band.md) separately if such a range is known.

Keep one fixed delay for the target relative to the reference across all sites. Use a delay interval and rates established independently of evaluation outcomes. Without this calibration withhold the numerical conclusion. Abrupt contact, a moving occlusion or a change of observed surface can violate the rate assumption. For an intensity observation apply the rate limit to intensity under the specified lighting, after shading. A rate bound on thickness alone is insufficient.

## Exact calculation

At site i let Fᵢ(t) be the cumulative sampling weight of the reference minus that of the delayed target. Normalize both readings over **all** sites. They must give each site the same total weight. Otherwise an arbitrarily large constant at that site can change their difference without violating the rate bound.

For a fixed delay the largest possible absolute difference between the two averages is

    B = Σᵢ Lᵢ ∫ |Fᵢ(t)| dt.

This applies [Vallender’s one-dimensional Wasserstein distance formula](https://doi.org/10.1137/1118101) at each site after normalizing its time distributions and restoring the common site weight. To see the bound directly, write the signal as its starting value plus the integral of its derivative. The constant cancels. Exchanging the two integrations leaves the negative integral of the derivative times Fᵢ. A derivative of −Lᵢ times the sign of Fᵢ attains the upper limit, and reversing it attains the lower limit. Moving every site by a common constant then matches any specified reference value. Scaling the slopes fills the interval between the extremes.

The [implementation](exposure_rate.py) integrates each affine piece of Fᵢ between consecutive sampling boundaries, including jumps from instantaneous observations. When the two endpoint limits have opposite signs, it sums the areas of the two triangles. The limits are taken inside the piece.

## Why only the two extreme clock offsets are needed

At a site, arrange both sampling distributions in order of time and pair equal ranks of cumulative mass. At each time t, the two sets of ranks already observed are initial intervals. The mass seen by exactly one distribution is therefore |Fᵢ(t)|. Integrating over time counts the duration between the two observation times for every rank. This proves the equivalent quantile calculation even with point masses.

A common delay moves every target quantile by the same amount. Each absolute difference of paired times is convex in that delay. The integral and the weighted sum are convex too, so the maximum B occurs at an endpoint of the allowed interval. Sum the site contributions before choosing that endpoint. For example, two equally weighted sites observed one tick early and one tick late, each with unit rate, have B = 1 throughout delays from −1 to 1. Choosing a different worst delay at each site would give 2.

For a reference reading in [l, u], the range of the target average is [l − max B, u + max B]. The absolute loss of one fixed prediction minus that of another is monotone in the common target, with constant tails. Evaluating the two limits gives its full range. This ranks fixed predictions of one target. If a clock shift also changes the predictions, that calculation no longer applies.

## Verification

Run `python -B observability/test_exposure_rate.py` from the repository root. The [independent checks](test_exposure_rate.py) expand synthetic exposures into uniform bins and point masses and integrate differences of paired time quantiles. They check 60 constructed pairs at eight delays each, alongside explicit controls for the shutter, clock, rates, site weights and paired loss. The tests require no photographs or fitted models.
