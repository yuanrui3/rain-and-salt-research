# What does keeping a signed normal change cost?

A codec for a pair of surfaces can preserve their difference well and still tilt both normals the wrong way. Suppose we keep the **entire decoded difference vector** at a site fixed. How much could an oracle improve the individual normals? This gives a geometric lower bound on error for that particular difference. It gives no storage rate or recipe for recovering lost data.

## A small change can impose a large cost

Take a site where nothing happened. Both original normals point straight up. Suppose the recorded stamp effect is a vector of length ε pointing equally right and up. Its error is only ε. Yet any two unit normals that reproduce this vector have a midpoint perpendicular to it. Their mean vertical component is at most

    √(1 − ε²/4) / √2.

This bound is attained by a midpoint pointing equally left and up. For 0 < ε < √2 both normals then point above the horizon. Their best possible mean squared endpoint error is 2 minus twice that vertical component. **As ε tends to zero the error tends to 2 − √2. At exactly zero it is zero.** A horizontal difference of the same length gives error 2 − 2√(1 − ε²/4), which vanishes continuously.

This discontinuity comes from insisting on the exact direction of even a tiny nonzero difference. If the allowed response error relative to the stored vector reaches ε, the two original vertical normals are feasible again. A small norm by itself cannot tell us whether storing that vector is worthwhile.

## How much tolerance removes the jump?

Keep the two original vertical normals. Let the stored vector have length ε and elevation β above horizontal, with 0 ≤ β < π/2. Allow the reproducing vector to differ from the stored one by at most ρ ε, where 0 ≤ ρ ≤ 1. Define

    δ = min(β, arcsin ρ),     γ = β − δ.

As ε shrinks through positive values, the optimal mean squared endpoint error tends to **2 − 2 cos γ**. Thus the discontinuity disappears exactly when the relative tolerance reaches sin β. At 45° this takes about 71% of the stored magnitude. With a 5° elevation the threshold falls below 9%.

![At 15° the limiting error reaches zero at about 26% tolerance. At 45° it takes about 71%.](chord.svg)

For ρ < 1 the ball of allowable vectors excludes zero. A ray meeting it must point within arcsin ρ of the stored direction. Indeed the distance from the stored vector to a ray at angle α is ε sin α for acute angles and ε otherwise. Every admissible ray therefore has absolute elevation at least γ. Its perpendicular plane permits a midpoint of height at most cos γ. This gives the lower bound 2 − 2 cos γ at every ε. At ρ = 1 the lower bound is simply zero.

For the other direction, rotate toward horizontal through δ and use the projected length ε cos δ on the new ray. Its distance to the stored vector is ε sin δ. Taking the highest midpoint in the perpendicular plane gives error

    2 − 2 cos γ √(1 − ε² cos² δ / 4).

For sufficiently small ε both endpoints point upward and this upper bound converges to the lower bound. The construction need not be optimal at finite ε. The allowed error here is measured against the **recorded** difference. The true difference in this example is zero. Replacing the recorded difference with a horizontal one changes the signal, even if the two magnitudes are close.

## Exact lower bound

Write a and b for the two original unit normals, m for their mean and x for b − a. For a prescribed change d, any candidate pair is u − d/2 and u + d/2. The unit constraints are equivalent to

    u · d = 0,      ‖u‖ = r = √(1 − ‖d‖²/4).

A length above two is impossible. Averaging the two squared endpoint errors cancels the cross terms and gives

    E² = ‖x − d‖²/4 + ‖m − u‖².

The first term is the familiar [response cost](PairResults.md). For a nonzero d let q be its unit direction and p = m − (m · q)q. Projecting the midpoint into the plane perpendicular to d gives

    minimum E² = ‖x − d‖²/4 + (m · q)² + (‖p‖ − r)².

Choose u along p with length r. If p vanishes every direction in the plane ties. At length two the only midpoint is zero. At length zero there is no plane constraint, so replace the last two terms by (‖m‖ − 1)². These are minima over all unit normals, including downward ones.

## Enforcing an upward surface

Let k be vertical and require both candidate normals to have vertical component at least c ≥ 0. The additional constraint is u · k ≥ H with H = c + |d · k|/2. Test the unconstrained optimum first. For a nonzero d project k onto the plane perpendicular to d, giving w. At d = 0 take w = k and p = m. If H > r ‖w‖ the change is infeasible. In particular a purely vertical nonzero difference is impossible for two upward normals. If p vanishes choose any feasible midpoint. If w vanishes and the problem is feasible there is no further restriction.

If the unconstrained optimum violates the bound, write e = w / ‖w‖ and t = H / ‖w‖. At the constrained optimum the vertical condition is tight. Indeed on the sphere of radius r the linear objective p · u has only one local maximum for nonzero p, and it was excluded. The remaining maximum is

    t (p · e) + √(r² − t²) ‖p − (p · e)e‖.

Use u = t e plus the remaining length along the perpendicular part of p, breaking a tie arbitrarily in the admissible plane. Replace the midpoint error in E² by ‖m‖² + r² minus twice this maximum. A strict upward rule may exclude a boundary solution. In that case the closed bound still applies, but attainment must be checked separately.

## Repairing an impossible recorded vector

A format that stores the difference directly can check whether **any** pair on a permitted patch could produce it. Let θ be the maximum tilt from vertical, so c = cos θ. Write h for the horizontal length of the difference and v for the absolute vertical component. Feasibility is exactly

    (h − sin θ)² + (v + cos θ)² ≤ 1.

To see this, set L = ‖d‖ and let β be the absolute elevation. For 0 < L ≤ 2, put α = arcsin(L/2). The highest possible value of the lower endpoint's vertical component is

    r cos β − (L/2) sin β = cos(α + β).

Hence α + β ≤ θ is necessary and sufficient. Multiplying L ≤ 2 sin(θ − β) by L and completing squares gives the disk above. Conversely the disk forces β ≤ θ and L ≤ 2 for nonzero d. The origin is feasible separately.

This disk also gives a minimum Euclidean correction. Alignment in horizontal azimuth and vertical sign minimizes distance at any fixed h and v. In those two coordinates project onto the closed disk. If the projection lies below v = 0, the nearest feasible point lies on the bottom segment from h = 0 to h = 2 sin θ. Clamp h to that segment. A vertical input has no preferred azimuth and any tie is allowed. The correction is for a single vector. It does not choose a midpoint, enforce spatial smoothness or preserve bytes.

For example, if both normals must stay within 30° of vertical, a proposed horizontal change of length 1.2 must shrink to at most 1. A difference of length 0.01 at elevation 45° is also impossible, however small its magnitude looks. These are constraints on a pair, even if each coordinate fits the allotted numeric range.

## A second check on the limit

For the two original vertical normals, requiring **each** squared error to be at most B is equivalent to requiring height at least 1 − B/2. For 0 ≤ B ≤ 2 the disk test tells us whether the tolerance ball intersects this feasible set. Its distance to the stored vector must be at most ρ ε. The sets grow with B, so bisection finds the smallest possible worst endpoint error to any desired precision in exact arithmetic, provided an upward solution exists.

The worst endpoint error bounds the mean from above. For the projected ray construction its value is 2 − 2 cos(γ + arcsin(ε cos δ / 2)). This has the same limit as the lower bound on the mean. At finite ε the two objectives can differ. The [test](test_chord_floor.py) checks the disk by a separate search over endpoint tilts and uses bisection to check the limiting prediction. The implementation uses floating point and gives no guarantee for decisions arbitrarily close to a boundary.

## Scope

The calculation is pointwise. Even if every site attains its minimum, the minimizing map may have no representation in a fixed set of bytes. The oracle sees the originals and cannot be substituted for the decoder in the [paired experiment](PairPlan.md). Preserving a vector change preserves its projection under a common linear light. Clipping, roughness and specular response need their own tests.

Run `python hodge/test_chord_floor.py` for constructed data only. The checks compare the constrained formula with a search over admissible angles and retain the zero case separately.
