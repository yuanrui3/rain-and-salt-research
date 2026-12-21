# Can integer bounds independently check the tilt result?

## Why another calculation?

The [tilt experiment](TiltResults.md) enclosed the variation between sampled lighting axes analytically. It allowed 10⁻¹³ for numerical error at the samples without proving that allowance. We know its outcome. This retrospective audit asks whether an independent computation with a derived rounding budget reaches the same decision. Publish this design and the constructed tests before evaluating the compressed fields with it.

The input boundary is explicit. Take the uncompressed and decoded binary64 triplets produced by the frozen [replay](horizon_score.py) as exact dyadic numbers, then normalize in real arithmetic. Keep the original analytic stamp, 672-byte codes, filter weights, 165 centres, 5 mm primary and centre secondary. Check the input selection and record a digest of the ordered triplets. No assertion covers the generation of these triplets, the choice of their encoding, real-world illumination or floating-point hardware rendering. The SHA-256 input digest covers reference, Area and Original in that order, each as little-endian binary64 in branch, site, component order. Use [the scorer](integer_score.py) only after publication.

## Fixed decision

At each width use all 16,385 distinct axes of the grid with 64 polar and 256 azimuth intervals. Include the seam once, every equatorial point and the pole once. Enclose the maximum over all axes with nonnegative vertical component. Report a win if the upper limit is strictly below −10⁻¹² and a positive witness if the lower limit is strictly above 10⁻¹². Retain an unresolved result otherwise. The primary test requires a win at 5 mm. No refinement, alternate constants or domain changes after scoring. An arithmetic failure invalidates the comparison. Preserve the previous negative over unrestricted axes.

## Scalar computation

The [identity](Horizon.md) and [collected expression](TiltPlan.md) give G(h) = K + Σ bᵢ·F(nᵢ,h). Each spatial coefficient is a signed multiple of 1/256. If the integer numerators are qᵢ and d = Σ qᵢ nᵢ, each signed list contributes the following to the numerator of K before multiplying by its method sign.

    π ‖d‖² + Σᵢ<ⱼ qᵢ qⱼ (sin θᵢⱼ − θᵢⱼ cos θᵢⱼ).

Each bᵢ receives qᵢ d with the same sign. The shared divisor is 3π × 165 × 256². Collect identical input triples and their pair products exactly. Use the [integer interval primitives](angle_box.py) on a 2⁻⁸⁰ grid, rounding products and quotients outward. For exact integer components uⱼ the floor of the scaled magnitude of a normalized component is the integer square root of the floor of 2¹⁶⁰ uⱼ² / Σ uₖ². The next integer supplies an upper endpoint. Use the same construction for the [sum of coefficient norms](integer_gap.py), called B below.

The bend ψ(c) = √(1−c²) − c arccos c is decreasing since ψ′(c) = −arccos c. Bound it at the two endpoints of the cosine interval intersected with [−1,1]. For an exact c ≥ 0 evaluate its angle as twice arctan of √(1−c²)/(1+c). For c < 0 use the complement. Three half-angle steps reduce the arctangent argument to at most 1/8. Fourteen alternating terms leave a remainder below (1/8)²⁹/29, less than 2⁻⁸⁰. Include an extra unit at both ends before undoing the halvings. Compute π by the same procedure using 4 arctan(1). For axis coordinates use square-root bisection of the quadrant and sign changes.

## Controlling the angular lookup near a pole

Use H = 2²⁵ units per coordinate for n and h, R = 2⁴² for b, C = 2²² for sine and angle, M = 2¹⁵ for cosine. Verify that each rounded component is within one unit of the whole scalar interval. Thus each coordinate vector differs by at most 2/H in norm and each coefficient by at most 2/R. Rounding the dot product of the coordinate approximations to the nearest cosine entry, then clipping, gives an error at most

    ε = 5/H + 1/(2M).

The first part covers 4/H + 4/H² from the two vector errors. Bounding arccos alone would give poor precision near aligned directions. Instead, with β the true angle and t the lookup angle, consider g(u) = sin(u) h − u n using the **true** unit vectors. Resolve n into its components parallel and perpendicular to h. Then ‖g′(u)‖ ≤ |cos u − cos β| + sin β.

On the interval joining β to t, concavity of sine gives |t−β| sin β ≤ 2 |cos t − cos β|. Also |cos u − cos β| ≤ ε throughout the interval. Its length is at most π√(ε/2) by 1 − cos |t−β| ≤ |cos t − cos β| and sin v ≥ 2v/π on [0,π/2]. In particular |t−β| ≤ 1 for the chosen grid. Integrating the derivative bound now gives ‖g(t) − g(β)‖ ≤ 3ε.

## Integer dot products and final bound

For each normal compute the two dot products of the rounded coefficient with the rounded axis and normal, flooring each to units of 1/R. Multiply by the corresponding integer sine and angle and subtract. The [grid evaluator](integer_grid.py) checks bounds on absolute integer sums before using signed 64-bit arrays. With L the sum of absolute integer coefficient components and J the number of collected vectors, require H L < 2⁶³ and 5 C (L + J) < 2⁶³. The same checks bound intermediate products and partial sums. Coordinate dot products including the rounding offset are bounded by 4H².

Since ‖F‖ ≤ 1+π < 5, rounding the coefficients costs at most 10J/R. The sum of rounded coefficient norms is at most B + 2J/R. Perturbing coordinates inside the two dot products costs at most 10/H times that sum. Flooring their values costs at most 5J/R. The two scalar lookup roundings cost at most 5/C times the sum plus 2J/(RC), using coordinate norms below two. The following conservative budget covers all terms.

    E = 20J/R + (B + 2J/R) (3ε + 12/H + 5/C).

If V is the largest integer sum divided by RC, enclose the maximum by

    [K_low + V − E, K_high + V + E + 5B(π_high/128)²/8].

The last term is the [interpolation bound](TiltPlan.md). Retain exact rational decision values. Test the angular table, near-parallel directions, quarter-circle coordinates, scalar intervals, synthetic positive and zero cases and deliberate overflow rejection before scoring. Run `python -B normal-geometry/test_integer_grid.py`. An independent scalar check must reproduce the integer sum at the winning grid index, and the independently evaluated angular value there must lie within the sample enclosure. A sampled disagreement is reported as a verification failure.
