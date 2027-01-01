# Can moving rain between hours split a visit window?

This mathematical extension concerns the warm soil update with a fixed initial state. If each hour’s depth increases with a common error, terminal excess and cumulative runoff are nondecreasing. Here the error can add rain early and remove it later. Soil and runoff no longer have to increase with the error.

**One success interval still suffices for affine nonnegative rain.** Fixed total depth is unnecessary. It matters how forecast corrections handle negative rain. Clipping individual hours at zero can split an interval, even when the raw changes sum to zero.

## Geometry of the event

For each hour i take nonnegative rain Pᵢ, an intake limit L = 10, pre-recharge capacity C = 59.4 and known retention 0 < rᵢ ≤ 1. Hold the retentions fixed across forecasts, but allow them to differ by hour. Let Xᵢ be soil excess after recharge and Yᵢ cumulative land runoff, both in mm. No evaporation, freezing, groundwater feedback or changing area enters this calculation.

    Xᵢ = rᵢ min(C, Xᵢ₋₁ + L, Xᵢ₋₁ + Pᵢ).

If P is affine in one or more forecast coordinates on a convex domain, Xᵢ is concave by induction. The pointwise minimum intersects the hypographs of the three concave terms. The admission in hour i is Xᵢ/rᵢ − Xᵢ₋₁, so

    Yₙ = Y₀ + Σ Pᵢ + X₀ − Xₙ/rₙ − Σᵢ₌₁…ₙ₋₁ (1/rᵢ − 1) Xᵢ.

The coefficients subtracted are nonnegative, so Yₙ is convex. This extends the [earlier timing argument](../hydro-cap/Timing.md) to varying retention and both decision thresholds. The success set Xₙ ≥ 50 and Yₙ ≤ 5 is convex. Along a closed bounded segment we get a closed interval, possibly empty or a point. This is a statement about a fixed shutter and one history family. It does not imply that a weighted vote across several histories is convex.

## A linear feasibility test

On a polyhedral forecast domain use one auxiliary variable zᵢ per hour and z₀ = X₀. Require zᵢ ≥ 0 and

    zᵢ ≤ rᵢ C,   zᵢ ≤ rᵢ (zᵢ₋₁ + L),   zᵢ ≤ rᵢ (zᵢ₋₁ + Pᵢ).

Add zₙ ≥ 50 and the displayed runoff inequality with every Xᵢ replaced by zᵢ. This formulation is exact for **existence of success**. The actual stocks satisfy the inequalities. Conversely every feasible auxiliary sequence satisfies zᵢ ≤ Xᵢ by induction. Replacing z by the true sequence raises terminal soil and can only decrease the expression for runoff. Thus feasible lower stocks imply actual success. This does not identify a physical trajectory from an arbitrary feasible sequence. It would not justify testing an upper soil bound with the same construction.

There are n extra variables and 4n + 2 inequalities beyond the forecast domain. On a line, minimizing and maximizing the forecast coordinate under those constraints gives the exact interval. On a polytope, checking actual success at every vertex certifies the whole domain. A single unsuccessful vertex disproves that universal guarantee without settling whether any forecast succeeds.

## One-dimensional piece count before testing

Start with two domain ends. Preserve the joint breakpoints of X and Y. A nonnegative affine input adds at most one interior intake breakpoint Pᵢ = L. The pool before applying C is concave. Its strict superlevel set above C is an interval, hence has at most two new interior endpoints. An isolated touch or a plateau with no excess creates no additional branch. A crossing at an old knot adds none. The new runoff has no additional changes of formula. Thus at most 3n + 2 knots suffice. This counts representation nodes, not the number of separate storms.

With clipped raw affine fields, first partition the forecast segment at all interior zeros of the raw hourly depths. Each closed piece has affine nonnegative rain, including its ends. For n hours there are at most n + 1 such pieces, so after merging overlapping or touching success intervals at most n + 1 disjoint components remain. No sharpness claim is made. The earlier common-direction case has a stronger monotonicity property.

## Scope

Use exact fractions and an independent calculation on small invented cases. Preserve both endpoints when two closed intervals meet. No sampled weather, learned dynamics, posterior adjustments to H3 or game data enter this calculation.

## Three hand checks

Use r = 50/51 and C = 59.4.

* With X₀ = 42, Y₀ = 5 and depths (10−b,b) for 0 ≤ b ≤ 10, neither cap binds above its limit. The terminal soil margin is 50(b−1)/2601 mm. Every case has the same total depth and runoff. Success is exactly [1,10]. The two extreme schedules even have the same unordered depths.
* With X₀ = 36, Y₀ = 5 and depths (10−b,10+b) for −10 ≤ b ≤ 10, runoff is 5 + |b| because storage cannot bind. At zero, terminal soil is 46r² + 10r > 50. Only b = 0 succeeds. Omitting a singleton would change this recommendation.
* With X₀ = 42, Y₀ = 0 and **clipped** depths (max(0,−b),2,max(0,b)) on [−10,10], neither cap rejects rain. Let H = 42r³ + 2r². Terminal soil is H−br³ on the left and H+br on the right. The exact success set is [−10,−22551/2500] ∪ [7517/867,10]. The total depth here is 2 + |b|. This is not a fixed-total example. The [normalization analysis](NormalizedPulse.md) addresses that distinction.

## Reproduction

From the repository root, run `python3 -B redistribution/redistribution_hand.py` for the three scalar examples. The [piecewise construction](redistribution.py) inserts rate and capacity crossings. The [separate check](test_redistribution.py) expands all affine upper supports of the stocks on short rational histories. The subtracted sum in the runoff formula is the minimum over independent selections of one affine upper support per hour, because all its coefficients are nonnegative. Intersecting the runoff half-spaces for all selections and the terminal stock half-spaces therefore gives an independent interval. Run `python3 -B redistribution/test_redistribution.py` for that comparison.
