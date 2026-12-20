# Can any monotone path overturn the drift explanation?

The [observed increase in continuous frost drift](../drift-terms/Results.md) involved weaker cancellation. Both reported sensitivity rules agreed. The [identification argument](../drift-terms/Identification.md) allows the allocation for a single pair to vary without bound if we require only a symmetric discrete gradient. Such a rule can have negative sensitivities even where frost increases in both physical coordinates. Here we restrict attention to paths along which neither coordinate reverses direction.

This is a retrospective robustness check. Publish this protocol and the synthetic checks before inspecting the bounds on the existing 164 synthetic pairs. Do not change any predictor, fold, coverage, fitting choice, threshold or inclusion rule. No new storms or held-out cases. The question concerns the continuous input, before conversion to bytes.

## Which sensitivities are included?

Write f(x,r) = A r s(x) with A = 0.85 and s the smoothstep saturated at 1. For a shift a = (u,v) from (x,r) to (y,t), let L be the divided difference of s, using its derivative if u = 0. Take the contribution of each coordinate to be the integral of its partial derivative against its own displacement on a continuous, piecewise smooth coordinatewise monotone path. Divide by its signed displacement to get its sensitivity. On a stationary axis allow limits of these rules as the displacement approaches zero. At zero total shift use the ordinary gradient.

Each sensitivity vector lies between the two coordinate orders

    A (r L, s(y))   and   A (t L, s(x)).

To see this for nonzero u and v, the rime sensitivity is an average of A s along the path, weighted by the fraction of signed rime change. It must lie between the endpoint values. The chain rule fixes the thickness sensitivity once the rime sensitivity is chosen. Both orders give the same scalar increment, so the vector lies on their line segment. Continuity extends the inclusion to stationary coordinates. Both component sensitivities are nonnegative and lie within the corresponding derivative bounds on the endpoint rectangle.

Conversely, to realize the mixture with weight λ on the first order, make fraction 1 − λ of the rime change first, then all the thickness change, then the remaining rime change. This gives the entire segment. For symmetry one can take λ = (1 + θ)/2 with θ a continuous function of the endpoints, antisymmetric under reversal and bounded by one in magnitude.

## How much can the allocation move?

Let a and b be wet-first and dry-first shifts. Let m and n be their nonnegative fixed coverage weights. At midpoint mixtures let C₀ be the contrast term from the [original definition](../drift-terms/Plan.md). Varying the mixtures adds A θ L (−v,u)/2 to each unweighted sensitivity. It follows that

    C − C₀ = −A det(a,b) (m Lₐ θₐ + n Lᵦ θᵦ) / 4
    |C − C₀| ≤ R = A |det(a,b)| (m Lₐ + n Lᵦ) / 4.

The shared term is S = D − C, where D is the observed scalar drift. Parallel shifts, or two saturated paths, give radius zero. For a single independent pair the endpoint orders can be selected independently even under a common symmetric continuous rule. The two ordered paths and their reversals are four distinct points in endpoint space. Put disjoint continuous tent functions centered there with prescribed heights in [−1,1] and opposite heights at reversed points. Use identical radii and zero elsewhere. This attains the bounds for that pair. Across many pairs, allowing separate choices can overstate the range because endpoint pairs can recur. Use the resulting **outer bounds** only.

### Synthetic witness

Take both starts at (0,0), ending at (1,1/2) and (1/2,7/8), with unit coverage. Use θ = ±clip(y − x, −1, 1)/4 throughout each calculation. In units of A/256, D equals 16 and C₀ equals 8. The two choices give C equal to −7 and 23, with S equal to 23 and −7 respectively. Thus even bounded monotone paths can reverse a component's sign while leaving a nonzero total unchanged. Run `python -B path-bounds/synthetic.py` for exact checks.

## Frozen numerical question

Reproduce the two [original fits](../drift-terms/measure.py) on the same four cells. Use all 164 pairs before coverage as primary. Repeat with reference coverage, omission of pair 30 from scoring only, and pair 30 alone. Keep clear sites. For each pair bound the following functions over [C₀ − R, C₀ + R], using endpoints and any interior stationary point.

- C², S² and their sum
- 2CS and D²

Average the individual bounds within each fit. Bound each higher-minus-lower difference by subtracting opposite endpoints. Report all six comparisons. Use the original tie tolerance of 10⁻¹⁴ in mean squares. The primary question is whether C² still decreases for **every** permitted rule while D² increases. Separately ask whether C² + S² decreases and 2CS increases for every rule. Require the entire interval to clear the tolerance for a strict sign. An interval touching the tie region is inconclusive for a strict claim. Crossing both signs alone does not establish a reversal for a common rule.

## Checks before interpretation

Use exact rational arithmetic on the reconstructed binary state and coverage coordinates. Check the radius against direct enumeration of the four coordinate-order combinations. Independently enclose each energy by completing the square around 0, D or D/2 as applicable. Recover the two earlier allocations inside the bounds and the earlier D² within 10⁻¹⁴. Verify both history and schedule swaps, and recombine the disjoint subsets to recover the full means. Stop on disagreement. This test cannot establish a new training effect, physical realism, a visible difference or performance on unseen storms.
