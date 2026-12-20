# Can one curve meet all the angular constraints?

The [separate tests](../angular-shape/Results.md) let a reading move in opposite directions for different inequalities. At 700 nm the largest separate bound was close to 1%. We now ask whether **one set** of adjusted readings can meet every inequality within that tolerance. This follow-up is motivated by the observed bounds. It has no new specimens or blind evaluation. We choose no material parameters.

## What the joint check means

Use x = 1 − cos φ and exactly the reflection family and limitations of the [shape derivation](../angular-shape/Plan.md). At distinct increasing nodes x₀,…,xₙ₋₁ require every divided difference on every subset, including the sampled values themselves, to be nonnegative. For this finite problem it is enough to require nonnegative divided differences on the n prefixes.

To see why, set P₀(t) = 1 and define Pₖ(t) as the product of (t − xⱼ) over 0 ≤ j < k. The [Newton interpolant](https://arxiv.org/abs/math/0502036) through adjusted readings z has the prefix differences as coefficients in this basis. Every Pₖ has nonnegative divided differences on every subset of this grid. If the whole subset lies among its roots, the difference vanishes. Otherwise cancel each selected root against its matching factor in the barycentric expression for the divided difference. The terms at those roots vanish. The result is the divided difference of the remaining polynomial at the surviving nodes. All remaining roots lie to the left of those nodes. Its factors and all their derivatives are nonnegative there. The product rule and the divided difference mean value theorem give the claim, including the single surviving node case. Nonnegative linear combinations preserve the property.

This is a finite-grid test. Even if the interpolant passes all grid inequalities, it need not have the same derivative signs between nodes, and a GGX mixture need not realize its values.

## Optimization and two witnesses

Let Aᵢₖ = Pₖ(xᵢ) and yᵢ be positive readings. Minimize r subject to

    c ≥ 0,   z = Ac,   |zᵢ − yᵢ| ≤ r yᵢ.

A positive constant below every reading gives r < 1. Set s = 1 − r. Maximize s over c,s ≥ 0 subject to Ac + sy ≤ 2y and −Ac + sy ≤ 0. Use exact arithmetic on rational pairs representing a + b√3, the initial slack basis and [Bland's pivot rule](https://people.ohio.edu/melkonia/math4620/bland.pdf). No solver tolerance enters the reported decision.

For an upper bound, provide z and check every subset by the divided difference recurrence. For a matching lower bound, provide signed q with Aᵀq ≤ 0 and Σ |qᵢ| yᵢ ≤ 1. For every feasible correction,

    qᵀy = qᵀ(y−z) + qᵀz ≤ Σ |qᵢ| |yᵢ−zᵢ| ≤ r.

Require equality of the claimed optimum, this lower bound and the maximum relative error of the feasible z. Recompute Aᵀq without the simplex tableau. Compare the old separate bounds to the joint optimum, rejecting any decrease. Check every inequality at the reported solution. An independent 80-digit implementation must recheck the witnesses to 10⁻²⁰ absolute tolerance. Stop interpretation on disagreement.

## An exact synthetic separation

For x = (0,1,2,3,4) and y = (1,1,1,2,3), only three individual inequalities need any adjustment. Their bounds are 1/16, 1/13 and 1/11. But the joint optimum is **1/10**. A feasible sequence is (9,9,11,18,33)/10. The lower witness is (3,0,−6,4,−1)/20. Its products with the five columns of A are (0,−4,0,0,−24)/20 and its weighted absolute sum is one. Thus separate tests pass at 9.5%, while the joint test fails.

We found this example by enumerating small integer sequences. It was selected to illustrate the distinction. It estimates no frequency of such gaps.

Verify this example along with a constant, a scaled sequence, an exactly feasible nonconstant polynomial, degeneracy, incorrect witnesses, and every sequence of length three or four with elements drawn from {1,2,3,4,5}. Validate the prefix reduction on the seven azimuths by explicitly checking each basis vector on every nonempty subset.

## Fixed report

Use the same [Dumont et al. source files, masks and attribution](../snow-angle/Results.md#verification-and-provenance), 30 complete sweeps, 18 exclusions, bands and geometry. Run no new scan selection. Each sweep is a separate problem. The primary question is whether any complete **700 nm** sweep needs **strictly more than 1%** jointly while every separate bound is at most 1%. Report every sweep and missing entry. For each band and specimen report complete and omitted counts, strict exceedances at 1%, 2% and 5% for both methods, and the increase in exclusions. Report all joint bounds and gaps above the separate maximum, including zeros. Use exact comparisons. Treat the three infrared bands as separate diagnostics. No inference from sample counts, no change to the earlier primary criterion, and no conclusions about visibility, instrument uncertainty or shader accuracy from a passing constraint.

Keep original measurements and the source-dependent witness vectors external. The offline package must reproduce the exact synthetic example, verify archived aggregate and per-sweep bounds and support regeneration with authenticated originals. Publish this design before the first joint calculation on the scans.
