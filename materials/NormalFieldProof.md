# A lower bound on the error of turning a normal map into height

A smooth height surface cannot match even the analytic target everywhere on one small square. Along its boundary **every smooth height reconstruction must miss the target normal by at least 0.001237 radians somewhere**. For the archived network the corresponding lower bound is **0.001508 radians**. The points of mismatch need not coincide.

These are conservative bounds on the largest angular error on a single loop. They concern exact conversion to a height graph. They do not estimate mean shading error, visibility, real frost depth or the relative quality of two materials.

## One fixed patch

We retained the first example from the [numerical study](NormalField.md), including its full mask, frost 0.70, phase 100, centre (1/8,1/8), flat orthonormal unit UV chart and square side 1/32. We already knew the numerical estimates. We now enclose the line integrals without assuming that agreement across quadrature methods establishes accuracy.

| Field | Enclosed circulation | Maximum slope error at least | Maximum normal angle error at least (rad) |
|---|---|---:|---:|
| Analytic target | [0.000161610462, 0.000162349908] | 0.001292883699 | 0.001237952875 |
| Archived network | [0.000196965155, 0.000205991422] | 0.001575721247 | 0.001508687125 |

The analysis concerns real functions with constants taken from the binary64 evaluator, including the sampled phases, directions and angular scale. Sine, cosine, tanh and arithmetic then have their real meanings. A discrete texture, a different chart or derivatives of rounded machine outputs are outside the claim.

## From circulation to an angular bound

Let g = −(nₓ,nᵧ)/n_z. For any continuously differentiable single-valued height H, the line integral of ∇H around the boundary is zero. Subtract it from the integral of g. The absolute result is at most the perimeter times the maximum length of g − ∇H. Here the perimeter is 1/8, so eight times the lower endpoint of each positive integral bounds that maximum from below.

Write q = ∇H and d = ‖g − q‖ at the point of maximum discrepancy. The normals are proportional to (−g,1) and (−q,1). The first two components of their unnormalized cross product already have length d. Clipping gives ‖g‖ ≤ √2 × 0.14 × 0.70 × 1.5 < M = 0.21, so ‖q‖ ≤ M + d. The angle θ in radians satisfies

    θ ≥ sin θ ≥ d / √[(1 + M²)(1 + (M + d)²)].

The right side increases with d because 1 + M(M + d) is positive. Substituting the lower bound on d therefore gives a valid angular bound, without assuming a maximum slope for H.

## Enclosing the edge integrals

Each edge uses 128 panels of width h = 1/4096. For the relevant slope component F along an increasing coordinate, enclose its derivative in [l,u] over a panel and its value at the midpoint m separately. For positive t integrate l ≤ F′ ≤ u between m and m+t and between m−t and m. Both forward increments lie between lt and ut. Taking their difference cancels the common linear part. Thus

    |F(m+t) + F(m−t) − 2F(m)| ≤ (u−l)t
    |∫panel F − h F(m)| ≤ (u−l)h²/8.

The absolute-value function centred on a panel attains the second bound. Reverse the sign on the top and left edges. Neither field required a clipping fallback on any of the 512 panels.

Separately, on a much smaller square of half-width 2⁻²⁴ at the same centre, the curl lies in [0.262548636705, 0.262711134815] for the target and [0.281747542160, 0.285229087723] for the network. These local bounds alone do not establish the circulation over the larger loop.

## Arithmetic and reproduction

Both checks use intervals with 160 fractional bits. Multiplication rounds each product range outward. Division uses a positive denominator and an outward reciprocal. On arguments of magnitude at most one the degree-40 Taylor remainder is bounded by 1/41! for sine and cosine and 3/41! for the exponential. Five angle doublings recover sine and cosine after division by 32. Six squarings recover exp(2x) from exp(x/32) for tanh. For the edge calculation monotonicity permits evaluating tanh at the two interval endpoints. Derivatives propagate by the chain and product rules.

The tests compare arithmetic against fractions, elementary functions against an independent decimal evaluation, and corner values and local derivatives against the original floating evaluator. They check a conservative field, a rotation, zero frost, a kink and the signed integral bounds. All certificate comparisons use integer bounds before display rounding.

[Local plan](NormalFieldProofPlan.md) · [Enclosures](normal-field-proof.txt) · [Arithmetic](normal_field_proof.py) · [Tests](test_normal_field_proof.py)
[Boundary plan](NormalFieldBoundaryPlan.md) · [Integrals](normal-field-boundary.txt) · [Edge calculation](normal_field_boundary.py) · [Tests](test_normal_field_boundary.py)
