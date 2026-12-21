# Which single reading helps with a change in weather order?

A reading that best limits the magnitude of a prediction error can leave the **sign** of the effect undecided. In the scalar example below, one endpoint measurement halves the worst-case error but can never establish a strict sign. Timing a crossing can establish a sign, yet it gives no improvement in worst-case error.

This is a new mathematical example following the [sampling ambiguity](Aliasing.md). It uses the same event lengths and dry translation. It allows a larger class of trajectories than two specified smooth candidates and introduces a separate bound on wet speed. It does not estimate an actual speed or recommend a sampling interval for a pond.

![For a = 1/2 the endpoint probe always leaves zero possible. Only crossing times outside three to five minutes settle the sign.](probe.svg)

## Model and measurements

Use eight minutes as the unit of time and a dimensionless increasing reading x. Let F(t) be the wet trajectory from zero, with F(0) = 0, F(t+1) = F(t)+1 and

    a ≤ (F(t)−F(s))/(t−s) ≤ 2−a      for t > s, with 0 < a < 1.

Piecewise linear paths are allowed. Since F is strictly increasing and onto the real line, wet evolution from x for time t is F(F⁻¹(x)+t). It composes exactly and agrees with translation by one after one unit, regardless of starting point. Dry evolution adds 2t.

Let h = F⁻¹(1/2). Apply wet and dry for one quarter unit each, starting at zero. Set

    p = F(1/4),     q = F(h+1/4)−1/2.

Wet then dry ends at 1/2+p. Dry then wet ends at 1/2+q. The target is Δ = p−q. Neither whole-unit samples nor additional internal updates determine it.

## Measuring the first endpoint

Each wet displacement lies in [a/4,(2−a)/4]. In fact every pair in this square is possible. Set h = 1/2. Join the points

    (0,0), (1/4,p), (1/2,1/2), (3/4,1/2+q), (1,1)

by straight lines and extend by translation. All four segment speeds obey the bounds. Write M = (1−a)/2. Without a probe the possible contrast is [−M,M].

Given p, the exact interval is [p−(2−a)/4, p−a/4]. It always contains zero. Its midpoint minimizes the largest absolute error, leaving radius M/2.

**No single reading of F(t) at a fixed time or F⁻¹(x) at a fixed level from zero can guarantee a smaller worst-case radius.** Reduce the query modulo one and consider the reply from F(t) = t. Keep that entire half of the unit interval equal to the identity. In the other half vary the displacement freely by the four-segment construction. All these histories give the same reply and their contrasts span an interval of width M. At the midpoint either half can be varied. This lower bound applies to these two probe families only. It excludes a direct measurement of the contrast or an experiment started at an arbitrary nonzero state.

## How much does bounded reading error cost?

For a fixed time, allow an unknown additive error at most e ≥ 0 in the observed position. The smallest achievable worst-case absolute error on Δ, optimizing over one fixed observation time and the estimator, is exactly

    M/2 + min(e, M/2).

For the upper bound measure p, clip its uncertainty interval to the admissible range and report the midpoint of the resulting contrast interval. The admissible p interval has width at most min(2e,M). The independent q interval has width M.

For the lower bound let r = min(e,M/2). If the query falls in the first half, use h = 1/2 and the two four-segment paths with

    p₊ = 1/4 + r,   q₊ = a/4,
    p₋ = 1/4 − r,   q₋ = (2−a)/4.

Their positions differ by at most 2r throughout that half. The average of the two positions is an admissible common reply, but the targets differ by M+2r. For a query in the second half exchange the roles of p and q. This covers every fixed time, including a query outside the first unit by translation.

The same lower bound applies if a single fixed-level crossing is also allowed with error at most e in **normalized time**. In the half containing the level, translate the half to start at zero. The two paths have speeds 1+4r and 1−4r on the first quarter, reversed on the next. Their inverse times separate most on the interval of levels [1/4−r,1/4+r], where the difference is 2r/(1+4r) ≤ 2e. Again one common reply suffices. Equal numerical tolerances for time and position are a convention in this example, not a sensor calibration.

## Timing the halfway crossing

The possible crossing times are

    h₀ ≤ h ≤ 1−h₀,    h₀ = 1/[2(2−a)].

The upper speed bound gives the minimum time for each half. The lower speed bound adds no tighter restriction because h₀ ≥ 1−1/(2a). Both halves take more than 1/4 unit.

For a half taking time H, its first quarter-unit displacement must lie in

    I(H) = [a/4,(2−a)/4] ∩ [1/2−(2−a)(H−1/4), 1/2−a(H−1/4)].

The second interval enforces the speed bounds on the remaining distance. Conversely, choose p in I(h) and q in I(1−h) independently. Replacing the last three time knots after 1/4 in the earlier construction by h, h+1/4 and 1 realizes them. Subtracting the two intervals gives exactly

    max(−M, (1+a)/2 − 2h) ≤ Δ ≤ min(M, (3−a)/2 − 2h).

Thus h < (1+a)/4 certifies a positive effect, and h > (3−a)/4 certifies a negative effect. Equality allows zero. At h = 1/2 the original full range survives. With interval timing uncertainty, intersect the time interval with the feasible range first. An empty intersection contradicts the model. Otherwise take the lower contrast bound at the latest feasible time and the upper bound at the earliest. These are sharp because the endpoints vary continuously and the intervening intervals are nonempty.

## Example in minutes

For a = 1/2 the feasible crossing times are 2 min 40 s through 5 min 20 s. A crossing strictly before 3 min gives a positive effect. A crossing strictly after 5 min gives a negative effect. A time estimate of 2 min 50 s with ±10 s uncertainty cannot certify a positive effect. Reducing that uncertainty to ±5 s raises the smallest compatible contrast to 1/48. These are invented values, independent of the storm and material evaluations.

Run `python observations/test_probe.py` for exact checks of [the interval calculation](probe.py) against a separate vertex enumeration, including noisy and impossible readings. The test compares 274 intervals against the vertices of the polytope in (h,p,q) defined by the four segment speeds and the observation bounds. It also checks noisy endpoint and inverse-time examples at five speed bounds. Run `python observations/probe_figure.py` for the diagram.
