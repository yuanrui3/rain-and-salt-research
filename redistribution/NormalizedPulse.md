# A fixed rainfall total can still hide a gap between successful trips

With a fixed total and **affine** nonnegative hourly depths, a [single interval](PulseRedistributionProof.md) describes the successful offsets for one visit. The same conclusion can fail if a correction clips negative hours and then rescales all depths to restore the original total. In the example here the trip succeeds at both ends of the correction range and fails in the middle. Filling the gap would change the nominal recommendation from home to a trip.

## Recover the actual forecast coordinate

For a specified total D > 0, let u be the vector of clipped raw amounts with sum S > 0. Return P = D u/S. Split at every raw zero. On one piece interpolate the raw endpoint vectors with fraction λ. Write S₀ and S₁ for their positive sums. Direct substitution shows that the normalized rain vector is a linear interpolation between the two **normalized** endpoints with a different fraction t,

    t = λS₁ / [(1−λ)S₀ + λS₁],
    λ = tS₀ / [(1−t)S₁ + tS₀].

This change of parameter is increasing, including when the two sums coincide. Solve for the success interval in t and carry its ends back into physical bias before combining members or visits. Each piece contributes at most one closed interval. With n raw affine hours the union therefore has at most n+1 components. Merge touching intervals, but never bridge an actual gap. A point at which every clipped input is zero has no defined normalization to a positive total and needs a separate policy.

The same construction applies on a convex region in several coordinates where the active raw hours are fixed. In the [linear feasibility test](PulseRedistributionProof.md), multiply every inequality by the positive affine denominator S, write z′ᵢ = S zᵢ, use z′₀ = S X₀ and replace S Pᵢ with D uᵢ. For example, zᵢ ≤ rᵢ(zᵢ₋₁+Pᵢ) becomes z′ᵢ ≤ rᵢ(z′ᵢ₋₁+D uᵢ). All resulting inequalities are linear. Positive S also lets one divide back in the reverse direction. This argument requires a fixed D and retentions independent of the correction. Each region has a convex success set, even though their union need not be convex.

## Three hours with an empty middle

Use millimetres. Start with soil excess 43 and prior runoff zero, capacity 59.4, intake limit 10 and hourly retention r = 50/51. Let D = 15+ε, where 0 < ε ≤ 1. Take raw rain (−b,D,b) for |b| ≤ 2ε. These signed values are an intermediate correction, never physical inputs. Clipping alone keeps the middle pulse above 15 and sheds more than 5 in every case. After restoring the original total the middle and positive outer depths are

    M = D²/(D+|b|),    J = D|b|/(D+|b|).

M stays above 10, J below 2, and even 43+D is below storage capacity. Only the middle pulse can shed water. Terminal soil is at least 43r³ + 10r² > 50. Runoff is M−10, hence success is equivalent to M ≤ 15, or

    Dε/15 ≤ |b| ≤ 2ε.

The two closed intervals are separated for **every** positive ε in the stated range. For ε = 1 the inner ends are ±16/15. For ε = 1/1000 they are ±15001/15000000. The correction preserves total rain and can be arbitrarily small. The family approaches an exact intake-induced event threshold as ε decreases. The discontinuity does not show that arbitrary small changes split outcomes far from a boundary.

## A failed transfer to the original retention

The same stock of 43 mm does **not** give the same result at r = exp(−1/48). The middle pulse supplies baseline terminal soil H = 43r³ + 10r² between 49.986655 and 49.986657 mm. For b < 0 the outer pulse comes first, adding Jr³. For b > 0 it arrives last, adding Jr. The minimum outer depths needed by the soil test are between 0.014204 and 0.014206 mm on the early side and between 0.013624 and 0.013626 mm on the late side. These bounds use the adjacent cubic and quartic alternating sums for r and outward rounding.

For ε = 1 the runoff test already requires J ≥ 1, enough on both sides. For ε = 1/1000 the largest possible J is below 0.002. The entire range fails. A separate constructed start of 43.2 mm puts the baseline above 50.174537 mm even at the lower retention bound and stays below capacity. It restores the two intervals for every stated ε. The original failed case remains part of the result.

## A common gauge need not mean a common interpolation fraction

Consider a separate two-hour example with soil excess 42, previous runoff 5 and retention 50/51. Normalize each member to 10 mm. One member changes from raw (8,2) to (20,0) as the physical fraction λ runs from zero to one. A second changes in reverse. Both have success exactly when the normalized second depth is at least 1 mm. A third member stays at (8,2) and always succeeds. Give them weights 3/8, 3/8 and 1/4.

The second depths of the first two members are 2(1−λ)/(1+λ) and 2λ/(2−λ). Member one succeeds through 1/3 and member two from 2/3. Each cutoff in its **own** normalized interpolation coordinate equals 1/2. Assigning that one local fraction to both members at once would combine two different physical forecasts.

| Physical fraction | Correct success probability | Probability if the local fractions are equated |
|---|---:|---:|
| 0 | 5/8 | 5/8 |
| 1/3 | 5/8 | 5/8 |
| 1/2 | 1/4 | 1 |
| 2/3 | 5/8 | 5/8 |
| 1 | 5/8 | 5/8 |

At the midpoint a fixed eligible trip has expected utility −1/2 under the actual conditional probabilities. The shortcut recommends that trip, while home earns zero. With the nominal decision made at λ = 0, the true worst loss from keeping that trip is 1/2. The shortcut would certify it at every fraction. No weight perturbation is required.

## Scope and arithmetic

The fraction checks are retrospective examples. They involve no observed forecasts or measured excursion outcomes. From the repository root run `python3 -B` with each of the following files.

* [Scalar thresholds](normalized_hand.py) for the rational retention and [bounds](normalized_retention.py) for exponential retention.
* [Table check](normalized_table.py) for the example with incompatible interpolation fractions.
* [Independent support calculation](test_normalized_interval.py) against the [fractional inversion](normalized_interval.py). It intersects half-lines in the original bias variable after clearing the positive denominator on each sign region. The comparison includes zero-length windows, simultaneous boundaries, and refusal of a zero denominator.
