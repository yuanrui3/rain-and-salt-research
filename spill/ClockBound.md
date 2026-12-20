# How much error can one drying clock hide?

A small average error per tick can persist over many ticks. The quantity needed for a reset followed by a return is the **accumulated error since that reset**. Consider a single site with dry tick factors exp(−rᵢ) and a common reference clock that advances by bᵢ. Both rates are nonnegative. At this site use one nonnegative scale a to predict rates a bᵢ. Immediately after a reset moisture equals 1. Subsequent dry ticks multiply it by the corresponding factor.

## All possible reset and return times

For a hypothetical reset at j followed by dry ticks through k, define R and B as the respective interval sums over j+1 through k. The absolute error in log moisture is |R−a B|. This includes a possible reset at time 0, and every return up to the final tick. It bounds queries a water history might never permit.

Let E(t) be the prefix sum of rᵢ−a bᵢ through t, including E(0)=0. The largest error over all such intervals equals max E − min E. Take the two extreme times in chronological order. This gives an exact linear scan for any fixed scale. If the return is fixed at the end, only differences from the last prefix matter. A single endpoint check can miss both extremes.

For log error at most δ and nonnegative rates, absolute moisture error is at most 1−exp(−δ). Indeed the larger moisture is at most one and the smaller is at least the larger times exp(−δ). This does not itself bound normal or roughness error without a response law.

## Best nonnegative scale with a fixed common clock

An interval with B=0 contributes an unavoidable error R. Each interval with B positive permits scales between (R−δ)/B and (R+δ)/B. The upper endpoints are nonnegative. Consequently the smallest feasible δ is the larger of

* the maximum R for an interval with B zero, and
* the maximum |R₁B₂−R₂B₁|/(B₁+B₂) over two intervals with positive B.

Use zero for either empty maximum. To see this, require each lower endpoint to be no larger than every upper endpoint and multiply by the two positive denominators. The two possible orders supply the absolute value. At that tolerance choose the maximum of zero and all lower endpoints. When the common clock never advances, choose zero.

The pair formula is a certificate for a fixed reference clock. The common increments must be chosen independently of this optimization. No optimality is asserted when they are fitted jointly with all site scales.

## A geometric solution without enumerating intervals

Plot one point for every prefix, including the origin. Its horizontal coordinate X is accumulated reference time and its vertical coordinate Y is accumulated true loss. Two parallel lines of slope a enclosing every point have minimum vertical separation

    W(a) = max(Y − aX) + max(aX − Y).

This is exactly the all-interval objective above. The distance is vertical, so dividing by the length of the line normal would solve a different problem. The narrowest vertical strip is also a linear program in three variables, the nonnegative slope and the two intercepts. Each prefix adds two linear constraints. [Megiddo (1983)](https://theory.stanford.edu/~megiddo/pdf/lp3.pdf) already provides linear-time methods for low-dimensional linear programming. We make no algorithmic priority claim.

Here, monotone X makes a short implementation possible. Each maximum is the upper envelope of lines in the scale a. Read the points backward for the first maximum and forward for the second. Both streams now have increasing slopes, allowing ties. For a repeated slope, keep only the larger intercept. For a new slope, find where the incoming line meets the last retained line. If the intersection is at or before that line's start, the old line is never uniquely optimal on its remaining interval. Remove it and repeat. The first retained line starts at zero.

Merge the two lists in breakpoint order, advancing both on a tie. The sum is convex. Its first nonnegative right derivative gives the smallest minimizing scale, including zero or the beginning of a flat minimum. The scan must stop because a final negative derivative would make a nonnegative width eventually negative. Each line enters and leaves a list at most once. The [solver](clock_fit.py) uses linear storage and a linear number of arithmetic operations. The cost of each rational operation depends on operand size. This is an offline fit with no timing claim.

## A misleading full-interval match

![The minimum vertical strip around the five prefix points has width 4/3. Matching the total gives a width of 2.](clock.svg)

For rates (2,0,0,2) and a unit reference clock, scale 1 matches the total exactly. Prefix residuals are 0, 1, 0, −1, 0. The two dry ticks in the middle alone give an error of 2. Our initial test incorrectly expected that scale to be optimal. The all-interval optimizer and an independent enumeration of intersections of the affine losses disagreed with that expectation. Each outer single tick requires error at least 2−a and the middle pair requires at least 2a. Their maximum is at least 4/3. At a = 2/3 the prefix residuals are 0, 4/3, 2/3, 0, 4/3, which attain this bound. The full-interval error rises to 4/3 as the worst interval improves.

## Reproduction

Run `python spill/test_clock_bound.py` and `python spill/audit_clock_fit.py` from the repository root. For 819 pairs of sequences with lengths 1–3 and increments in {0,1,2}, the strip solver and the full interval formula agreed on both the smallest scale and the minimum error. A separate enumeration of all pairwise line intersections of the signed interval losses gave the same optimum. The tests also cover flat clocks, fractional inputs, a long proportional history and ties. Render the example with `python spill/clock_figure.py`.

For each short pair we checked the optimum, scales 0, 1/2 and 1, and the full-total match where defined. Direct sums over every interval agreed with the prefix width. For a scale p/q in lowest terms we multiplied both rate series by q log 2 so each decay factor was an exact power of 1/2. Direct rational products satisfied the moisture bound on every interval. With zero predicted or zero true decay throughout, the worst-case bound was attained. The rescaled checks test the inequality, independently of any fitted material response.
