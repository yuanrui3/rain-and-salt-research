# Checking continuous intake with one cone per rain segment

The [station example](KnotIntake.md) changes a decision when the intake limit is applied inside the hour. We can retain a single interval of successful corrections for **affine station rates**, even though the previous piecewise linear construction no longer applies. The following argument only resolves intake within an hour. Storage is capped before recharge and decays at the end of the hour, as in the [earlier recurrence](PulseRedistributionProof.md).

## One segment

Let the two nonnegative rain rates be a and c, the constant intake limit be L, and the fixed duration in hours be h > 0. Rates have units mm/h. Write u = h(a−L), v = h(c−L) and P = h(a+c)/2. With immediate loss of water above the rate limit and linear interpolation, the amount shed before testing storage capacity is

    Q = ∫₀¹ max(0, (1−t)u + tv) dt.

A proposed upper bound R is valid exactly when there exists w satisfying

    R ≥ 0,    E = R − (u+v)/2 ≥ 0,
    w ≥ 0,    w ≥ u/2 − R,    w ≥ v/2 − R,
    w² ≤ RE.

All variables are depth equivalents. The last relation is a rotated second-order cone, or equivalently the Euclidean norm of (2w, R−E) is at most R+E. Thus the inequality needs only an affine expression for E, one auxiliary w and one cone beyond R.

To see this, exchange the endpoints if necessary so u ≥ v. For u ≤ 0 the integral vanishes and w = 0 works for all R ≥ 0. For v ≥ 0 the integral is (u+v)/2, exactly the bound imposed by E ≥ 0, and w = 0 again suffices. Otherwise u > 0 > v. The positive triangle has area u²/[2(u−v)], strictly below u/2. It exceeds (u+v)/2 by v²/[2(u−v)]. If R ≥ u/2 just take w = 0. Below u/2 the smallest possible w is u/2−R. Expanding its squared inequality cancels R² and leaves u² ≤ 2R(u−v), precisely the triangle bound. This also explains why an hourly average alone omits a constraint.

## One store over many hours

Take nonnegative affine endpoint rates on a convex correction domain. Leave initial excess X₀ and previous runoff Y₀ fixed. At hour i set

    Xᵢ = rᵢ min(C, Xᵢ₋₁ + Pᵢ − Qᵢ),     0 < rᵢ ≤ 1.

Here P and Q may sum several segments within a fixed recharge interval. For a feasibility test use the cones above on each segment and bound auxiliary stocks by

    z₀ = X₀,    0 ≤ zᵢ ≤ rᵢC,    zᵢ ≤ rᵢ(zᵢ₋₁ + Pᵢ − Rᵢ),

where Rᵢ is the sum of that hour's proposed excess bounds. Require zₙ ≥ 50 and

    Y₀ + Σ Pᵢ + X₀ − zₙ/rₙ − Σᵢ₌₁…ₙ₋₁ (1/rᵢ − 1)zᵢ ≤ 5.

This last constraint counts **all** runoff by subtracting total admission from rain. Adding Q again would count the rate excess twice. The true trajectory with R = Q is feasible on success. Conversely any feasible z is at most the true X by induction because R ≥ Q. Using true stocks improves both inequalities. The auxiliaries certify existence and need not be physical records themselves.

The feasible set projects to a convex set of corrections. On a bounded closed line segment, continuity of the physical recurrence also includes the interval ends, with empty and singleton cases allowed. The triangle depends nonlinearly on the two endpoint rates. For example, with v fixed at −1 and u > 0 its second derivative in u is 1/(u+1)³. An algorithm that just joins threshold knots with straight lines need not be exact.

If rates are rescaled to a fixed total on one sign cell, the positive common denominator S is affine there. Multiply the depth variables, constants and affine inequalities by S, using primed variables for every scaled unknown and replacing S times each normalized rate by its affine numerator. The cone remains unchanged in form because both sides scale by S². Division by S recovers the original system. This handles one cell at a time, and does not connect separate success components across cells. No such argument is made for retention that varies with the correction, snow phase, decisions that change the horizon, or ensemble voting across different success sets.

[Scalar identities](intake_cone_hand.py) passed for flat, touching and crossing examples in both directions. The [independent test](test_intake_cone.py) integrates at the crossing directly. This is an algebraic feasibility argument. No optimizer performance, numerical tolerance or game accuracy was measured.
