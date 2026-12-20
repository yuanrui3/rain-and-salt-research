# Is pointing accuracy enough for the snow comparison?

At 700 nm, a pair of measured views [excluded the flat reflection family](../aperture-balance/Results.md) at a 5% per-reading tolerance if opposite offsets in each aperture received equal weight. With unrestricted weights the pair admitted a fit. A detector can have its mean direction on target even if no two opposite offsets receive matching weight. Can the weaker condition still exclude the family?

This retrospective sensitivity analysis uses exactly the [previous two views and detector geometry](../receiver/Plan.md). It introduces no new measurements or sample selection. Publish this design and the synthetic check before computing the new detector bounds and comparing them with the three fixed ratios. No search over alternative angles, thresholds, grids or slope choices after scoring.

## Keep the first angular moment

Write a ray as z n + x e₁ + y e₂ in the local orthonormal basis of the [receiver calculation](../receiver/cone.py). For an angular radius γ, set R = sin γ. Let X = (x,y), with ‖X‖₂ ≤ R. Allow a different probability distribution of rays at each view. Require only

    ‖E X‖₂ ≤ δ R.

Zero means that the mean ray points along the nominal axis. The mean of the two tangent components is constrained, rather than a centroid in degrees or on the illuminated surface. Use δ = 0, 1/10 and 1. The final setting is unrestricted. Use γ = 2.05° as primary and 0° and 1.025° as controls.

A mixture with fraction 1−δ centrally symmetric and fraction δ arbitrary satisfies this condition by the triangle inequality. Therefore the [previous lower witnesses](../aperture-balance/results.txt) at the same numerical cap apply. The converse fails. Three equal masses at tangent offsets proportional to (1,0), (0,1) and (−1,−1) have zero mean and no reflected partners.

## A computable upper bound

For a response h(X) and any vector b,

    E h ≤ max_X [h(X) − b·X] + δ R ‖b‖₂
    E h ≥ min_X [h(X) − b·X] − δ R ‖b‖₂.

This follows by adding the linear term back and using Cauchy–Schwarz. The general strategy of integrating a pointwise envelope under moment constraints is classical. See [Bertsimas and Popescu, Theorem 2.1](https://www.mit.edu/~dbertsim/papers/MomentProblems/Optimal-inequalities-in-probability-theory-A-convex-optimization-approach-SIAM15.pdf#page=5) for a probability example. We need a valid bound, with no assumption that our plane is optimal.

Retain the original A (45°, 0°) and B (70°, 60°), at 30° incidence. The [reflection law](../cross-view/Plan.md), positivity check, Fresnel separation, diffuse term and mixture argument are unchanged. As before bound h = 1/P on the same 12 by 12 disk partition for each of 2,048 intervals of squared width. Use the left endpoint for A and the right for B. Bound the response above on A and below on B. The slopes may differ by view and interval.

Use two planes for each view. The first has zero slope. For the second, use the centred secant in each tangent coordinate from opposite axis rays on the existing 99% angular ring. At zero radius use only the first. For reproducibility, compute each secant from the two upper response bounds on A or the two lower bounds on B, dividing the signed difference by twice the positive lower enclosure of sin(0.99γ). Round slopes down at scale 10³⁹. This is a choice of plane. Its accuracy as a derivative cannot invalidate an envelope. Bound the linear term over the whole cell rectangle, including any part outside the disk. Round every response and the norm correction outward at scale 10³⁹ using integer arithmetic. Take the tighter of the two upper bounds on A and of the two lower bounds on B. Require a positive denominator. Maximize their ratio over widths and include one for diffuse.

## Decisions and checks

The primary question is whether all three previously reported 700 nm ratios still exclude this family at 5% with δ = 0 and radius 2.05°. At every radius and cap report the outer ratio interval, minimum relative error bounds and all three decisions at 1%, 2% and 5% using the [same strict rules](../receiver/Plan.md#fixed-computation). Compatibility is for this pair alone. Leave uncertainty unresolved. Do not infer a measured detector property, physical cause, neural improvement or suitability for rendering from this sensitivity analysis.

Before scoring, verify the zero-centroid asymmetric example, constants, affine responses, plane signs, both axes, negative slopes and discrete distributions by exact enumeration. Check agreement of the upper ratios against an independent floating point calculation using separate vector geometry and direct box corners at every width to 10⁻⁹. Require exact one at radius zero, nondecreasing bounds in δ, enclosure of the earlier lower witnesses and agreement with the unrestricted receiver bounds at δ = 1 to 10⁻¹⁵. Require identical decisions from a separate fractional discrepancy calculation. Stop interpretation on any disagreement.

Run `python -B centroid/test_moment.py` for the synthetic checks. They do not load detector geometry or measurements.
