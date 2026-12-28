# Seven readings suffice throughout a continuous time window

For one fixed selection, a bound over **every time from 15 to 225 seconds** gave the same byte ranges as the five sampled times. Even allowing a different observation time at each coordinate, none of the 9,216 opposing pairs could agree. A [separate check at the five original times](RankInner.md) also rules out every fixed six-position selection for this model.

We considered only positions 3, 4, 6, 21, 40, 41 and 53 for the upper bound. Position 4 × site + lamp identifies one registered linear byte. The gain is exactly one and each brightness can change independently by 1% before rounding. We used the same 16 training surfaces, two materials and three physical schedules for each weather order. The original two histories are the only labels to recover. These assumptions are essential.

## What changes continuously?

Fix the binary64 rime r at the central observation of each history and schedule. For time t in seconds after the skip, the input to the material is

    f(t) = 0.85 r exp(−11(t−120)/72000).

We interpret the finite feature values, normalized wave directions and learned coefficients as exact input constants. Elsewhere we use real arithmetic, decimal coefficients as written and the ideal normalized half vector of each side lamp. The binary64 implementation supplies the inputs, but the conclusion describes this mathematical extension. It does not bound rounding error in a game engine.

## How to check all times

1. Enclose the interval of frost inputs using its two endpoints. For each site evaluate [both possible material formulas](../materials/ice.py) separately for their respective candidates. Carry intervals through the reference ridge formula or the two neural layers, clipping, normalization, roughness and lighting. No monotonicity of the neural response is assumed.
2. Multiply the brightness bounds by 0.99 and 1.01 before linear byte rounding. If the new codes remain inside the [five-time intervals](RankEnvelope.md), stop for this coordinate. Otherwise bisect the frost interval. At the depth limit retain both outer bounds, even if loose.
3. Include the finite codes in the resulting intervals. Test every opposing pair for a disjoint coordinate. A match of outer intervals alone would have been inconclusive.

The [calculation](rank_continuum.py) used 436 interval evaluations with maximum depth eight. None of the 1,344 coordinate ranges widened. The smallest separating gap was one byte. Evaluating 129 sample inputs per candidate supplied an additional diagnostic. The enclosure is what covers unsampled inputs.

## Arithmetic details

The [interval primitives](rank_bounds.py) represent endpoints as integers divided by Q = 2⁹⁰. Floors and ceilings of integer quotients give outward bounds. A product uses all endpoint combinations. The affine layers sum exact integer weight products before division by Q. The code checks that the binary64 network constants admit this scaling. An integer square root and its successor enclose each nonnegative root.

For an exponential at x, set N = 2³⁶ and y = x/N. For |y| < 1,

    1 + y ≤ exp(y) ≤ 1/(1 − y).

The lower bound follows from convexity and the upper bound from the same inequality at −y. Repeated squaring with outward rounding yields a bound for exp(x). Hyperbolic tangent follows from (1−exp(−2|x|))/(1+exp(−2|x|)) and odd symmetry.

For the logarithm of the half-vector cosine c, the dot product of two unit vectors is at most one. The calculation verifies a lower bound of one half. With z = 1−c, sum the first 40 terms of −log(c) and bound the remaining positive terms by 2z⁴¹/41. A final exponential encloses the power used in the highlight.

See the [plan](RankContinuumPlan.md) and [counts](rank-continuum.txt). The bound does not extend to a different material bank, uncalibrated gain, other weather, human visibility or recovery of the original image.

[Changing the exposure gain](RankGain.md) tests a different assumption at the five original times.
