# What the residual check can certify between samples

The [planned audit](ResidualAuditPlan.md) adds an allowance to the measured residual at the ends of each time cell. This protects against a differential equation error that rises and falls between the sampled times. Here we verify the constants and show how much slack the allowance can contain. These are [analytical controls](CurvaturePlan.md), independent of the fits.

## Derivatives and units

With normalized time z = t/24 and H = tanh(3(z−j/7)), set v = H². Differentiating with respect to z gives

    H'   = 3(1−v)
    H''  = −18H(1−v)
    H''' = −54(1−v)(1−3v).

On [0,1], the last polynomial factor 1−4v+3v² takes values from −1/3 to 1, with its minimum at v = 2/3. Thus the successive absolute bounds 3, 18 and 54 are valid. The product rule gives |(zH)''| ≤ 6+18 and |(zH)'''| ≤ 54+54. The extra linear basis z contributes nothing to either derivative.

Let W index the three predicted outputs. For each output sum the absolute coefficients of its eight zH features **after** combining the fixed input branch. The branch has no time derivative for one fixed forcing and a varying query time. The bounds on the second and third state derivatives in hours are respectively 24W/24² and 108W/24³. The second derivative of the cubic rate basis in z is 6−12z. For the residual d = predicted derivative − A times predicted state − (u,0,0), this gives

    |d''| ≤ 108W/24³ + |A| (24W/24²) + (2|a−2b+c|+6|d₀|,0,0)/24².

Here |A| is the entrywise absolute generator matrix, and d₀ is the cubic forcing coefficient. The residual has units of mm/h. Its second derivative has units of mm/h³, so multiplying the bound by a cubed time step gives a water depth in mm. A predictor that changes its input branch with the query would need additional terms.

## Sharp single-cell bound

Take a scalar residual with endpoint values a and b on [0,h], with |d''| ≤ M. Let l(t) be the line joining those values and define

    p(t) = l(t) + M t(h−t)/2.

The function d−p is convex and zero at both endpoints, hence d ≤ p throughout. The upper bound on the integral of the positive part is exactly the integral of max(0,p), since p itself satisfies the constraints. Apply the same construction to −d to bound the negative part separately. When M is positive, integrate the quadratic over its positive interval clipped to the cell. A valid primitive is

    a t + ((b−a)/h + Mh/2) t²/2 − M t³/6.

A nonpositive maximum gives zero. For M = 0 the positive part of the straight line suffices. By convexity of the positive part applied to l and nonnegativity of the arch, the exact upper integral cannot exceed

    h [max(0,a)+max(0,b)]/2 + M h³/12.

This last expression is the original audit allowance. There is no change to its numerical rule.

| Unit-duration example | Sharp upper integral | Audit upper bound |
|---|---:|---:|
| Both endpoints 0, M = 2 | 1/6 | 1/6 |
| Both endpoints −3/16, M = 2 | 1/48 | 1/6 |
| Endpoints −1 and 1, M = 0 | 1/4 | 1/2 |

In the middle example the positive interval is (1/4,3/4). A test that ignored curvature would return zero even though the residual can be positive inside the cell. The audit is conservative by a factor of eight here. This does not imply any particular amount of slack for the fitted models. Endpoint slopes need not match across adjacent maximizing arches, and the positive and negative extrema need not be attained by one function. [Rational checks](check_curvature.py) cover these examples and the accumulated time scaling. No floating-point guarantee is inferred.
