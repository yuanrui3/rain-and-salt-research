# Does every site need the same light direction?

The [two-direction comparison](AssignmentResults.md) preserved the ranking for every assignment. It samples just two azimuths at one elevation. Now allow a different unit lamp at each of the 16 registered sites, **anywhere within 45° of vertical**. Does the increase in squared diffuse drift survive every such field of directions?

## Scope

Keep the exact [fixed-lamp design](FixedLampPlan.md) and [assignment controls](AssignmentPlan.md). The primary comparison is eight-bit frost on all 164 previously inspected synthetic training pairs. Repeat with continuous frost and with pair 30 omitted from scoring alone at both precisions. No retraining or new groups. One direction per site stays fixed across all storms, orders, schedules and training weights. Every lamp has unit intensity. All normals must pass the original front-facing check. No occlusion, attenuation or specular term. This enlarges a sensitivity set. It gives no probability distribution and imposes no spatial smoothness.

The signed score remains the higher minus lower training weight difference in mean squared diffuse drift. At each site construct Q by averaging the difference of the two outer products of four-cell normal contrasts across pairs. Keep both numerical reconstructions, binary64 inputs, integer normalization check and the conservative 224/2⁸⁰ allowance on the signed response. Check the site matrices against the saved X and Y projections and their average against all six entries of the [common matrix](fixed.txt).

## A certificate in three dimensions

Let C be diagonal with entries −1, −1, 1. A unit lamp l in the cap satisfies lᵀCl ≥ 0. If λ ≥ 0 and the symmetric matrix

    Q − λC − bI

is positive semidefinite, every allowed direction has response lᵀQl ≥ b. Check this with exact rational arithmetic on every principal minor, including all three two-by-two minors. Apply the same argument to −Q to obtain an upper bound. Floating-point eigensolvers may propose multipliers and directions. They never decide a sign. A zero matrix permits a zero bound. A failed proposal must use a valid weaker bound or be reported inconclusive. No assumption of exact duality is necessary.

For an attainable value store a rational slope pair x,y with x²+y² ≤ 1. The lamp is (x,y,1) divided by its length. The squared response follows by dividing the quadratic by 1+x²+y². The lower certificate and a feasible direction bracket the site minimum. Negating the matrix gives the corresponding maximum bracket. Because the directions may be chosen independently at each site, average the bounds over all sites with equal weights. Keep the same witness field across reconstruction paths. Evaluate every witness on both paths. Subtract or add the component allowance after averaging. The [geometric derivation](LocalGeometry.md) explains why a sharp real multiplier exists and why the certificates do not rely on finding it.

## Decisions and checks

Report an enclosing interval for the minimum and another for the maximum, covering both paths. Certify a strict uniform sign only if the entire outer range excludes zero. Report mixed only when two actual direction fields give opposite signs with margin on both reconstructions. Otherwise report unresolved. Preserve wide intervals. Do not choose a weaker lighting restriction or a different omission after scoring.

Re-evaluate the chosen 16-site fields directly from the four original responses on both paths with at least 52 decimal digits. Require agreement within 10⁻¹⁹ in mean square for each arm. Independently recheck the stored rational certificates, input summaries and every witness. Include the earlier two fixed directions as controls. Before fitted scoring test repeated eigenvalues, the boundary, the vertical direction, indefinite inputs, zero and corrupted certificates on constructed examples. Publish this plan before inspecting any new fitted outcomes.

## Reproduction sequence

Before scoring, run the three synthetic tests from the repository root. The [matrix tests](test_local_bound.py), [independent verifier tests](test_local_verify.py) and [rank reduction example](test_local_geometry.py) do not score the fitted fields. After protocol publication the [scorer](local_score.py) writes the proposed certificate archive to standard output. The [verifier](local_verify.py) and [replay](local_replay.py) expect that output as `normal-geometry/local.txt`. The first checks signs and feasible directions by exact elimination. The second recomputes site matrices and evaluates the chosen directions directly. Different numerical eigensolvers may propose different valid rational values. Retain the original archive for verification.
