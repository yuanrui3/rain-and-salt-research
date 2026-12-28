# Which normal reversals can the wave field produce?

In the [fixed-site example](Entrant.md), two film amounts 1/8 and 5/8 fall to 0 and 1/2. The difference stays constant. Consider the analytic material with its four fixed wave directions, arbitrary wave phases and unchanged coordinates between times. The following statement is specific to this formula and these film amounts.

**For a nonflat site the normal distance decreases if q ≤ 1.04 and increases if q ≥ 1.08**, where q is the exponential of twice the scaled wave height H defined in the example. In the intervening band the length of the tangent vector matters. A second mathematical sign change at very small q lies outside the range of the wave field. A flat site always ties.

## Component clipping cannot interfere

The [analytic material](../materials/ice.py) clips the two components separately before multiplying by 0.14 and the film amount. The sum of the absolute wave weights is 1.20. Multiplying by the largest ridge factor 1.38 gives 1.656, too large to rule out clipping at 1.5. The wave directions give tighter bounds.

| Wave | Weight magnitude | Upper bound for absolute x contribution | Upper bound for absolute y contribution |
|---|---:|---:|---:|
| (3.1, 1.7) | 0.44 | 0.40 | 0.22 |
| (−1.9, 5.7) | 0.32 | 0.15 | 0.31 |
| (7.9, −2.3) | 0.18 | 0.18 | 0.06 |
| (6.4, 8.2) | 0.26 | 0.22 | 0.21 |

Each entry bounds the absolute weight times the corresponding component of the unit direction, since a sine has magnitude at most one. The two sums are 0.95 and 0.80. Even 1.38 × 0.95 is only 1.311. These bounds hold for all phases, without assuming that the maxima coincide.

## Two thresholds for a fixed nonzero slope

Use the earlier notation a = g(1/8), b = g(5/8), c = g(1/2) and s = k². The tangent vector before applying g has length k, bounded by 0.14 × 1.20. The sign of the change in unit-normal distance is the sign of

    c − b + a + s a b c.

Write t = exp(0.45). For each film f take z = q times the corresponding factor t⁻³, t or 1. Then

    g(f) = f (0.65 + 4.22 z + 0.65 z²) / (1 + z)².

Multiply by the three positive squared denominators. The resulting polynomial is the raw numerator plus s times a polynomial with strictly positive coefficients. In the notation of the [raw threshold calculation](ridge_threshold.py), the raw numerator is (2.92/8) q times the quartic. The added polynomial is 5/128 times the product of the three quadratic numerators before multiplying by f.

For 0 < s ≤ 49/1058, which includes every nonzero slope of this generator, the degree-six coefficients in ascending order have signs

    +  −  −  +  +  +  + .

The [interval calculation](unit_ridge.py) checks that the two negative coefficients remain negative at the upper limit of s. The three middle positive coefficients are already positive at zero. The constant and leading terms come only from the added product. By Descartes' rule there are at most two positive roots, counting multiplicity.

The polynomial is positive at zero. Even at the upper limit of s it is strictly negative at both 1/2500 and 1.04. At 1.08 it is positive even at s = 0. Thus for every fixed nonzero k in range there are exactly two positive roots, one in (0, 1/2500) and one in (1.04, 1.08). The sign is negative between them. The larger root decreases as s increases, since increasing s raises the polynomial strictly at every positive q.

## Which part of this result applies to the material?

The scaled height satisfies |H| ≤ 3.2 × 1.20 = 3.84. Therefore q ≥ exp(−7.68) > 1/2500. The entire first positive region is excluded, even before accounting for any dependence between height and slope. This bound follows from an upper bound on exp(7.68) using its first 41 terms and a geometric bound on the remaining tail.

The sign bounds apply pointwise when k varies across sites. They do not assert that any particular path through the field crosses a root exactly once, or that a freely chosen pair of q and k occurs on a rendered surface. No such threshold is implied for the learned materials.

## Checks

The threshold count was derived after inspecting the nineteen sites and the raw sign calculation. It uses no new sites. From the repository root run `python -B restart/unit_ridge.py` and `python -B restart/check_unit_ridge.py` with NumPy and assertions enabled. The first bounds the coefficients with rational intervals. The second checks the range certificate, evaluates the original normalized dot products at six bracket pairs and checks the polynomial against direct expressions at 21 settings. The high-precision numerical checks supplement the interval proof.
