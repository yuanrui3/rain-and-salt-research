# Why a tenfold reduction in tilt can hide a hundredfold change in signal

In the [four-light model](RingGain.md) with unknown common gain, the first roughness signal that cannot be absorbed by changing gain and tilt is generally quadratic in tilt. Its strength also depends on azimuth. With tilt length d and azimuth φ, the residual norm satisfies

    R = |K(r)| d² |cos(2φ)| + O(d⁴).

This is a local statement at fixed roughness r in (0,1). The remainder is absolute. It gives no positive lower bound when the coefficient vanishes. On the diagonals the exact ambiguity already proved makes R zero near the flat state.

## Derivation

Expand the one-lamp response F(a,1,r) as c₀ + c₁a + c₂a² + O(a³). Put p = 2/r² − 2 and w = (3/√10)^p / 2. Then

    c₀ = 0.8 (0.3 + w)
    c₁ = 0.6 (0.3 + w) + 0.8 wp/3
    c₂ = w [0.6 p/3 + 0.8 p(p − 1)/18].

Let g denote gain, initially one. Split the four observations into their mean, the two opposite-lamp half differences and the contrast against the unit vector (1,1,−1,−1)/2, in lamp order +x, −x, +y, −y. The first three quantities have expansions

    g [c₀ + O(d²)],   g [c₁x + O(d³)],   g [c₁y + O(d³)].

The fourth equals g [c₂(x² − y²) + O(d⁴)]. Restoring z = √(1 − d²) changes the constant brightness at order d² equally in all four observations. That term cancels in the contrast. Odd powers of a cancel within each pair.

Change r at unit rate and choose log gain and tilt rates so that the first three quantities stay fixed. This solve is analytic locally because the three nuisance derivatives there have nonzero diagonal entries c₀,c₁,c₁ at zero tilt. Primes denote roughness derivatives. Differentiating gives

    (log g)′ = −c₀′/c₀ + O(d²)
    (x′,y′) = (c₀′/c₀ − c₁′/c₁) (x,y) + O(d³).

The orders also follow by reversing both tilt components, which leaves the mean even and both half differences odd. Thus the adjusted derivative is entirely along the unit contrast, with signed component

    K(r) (x² − y²) + O(d⁴),
    K = c₂′ + c₂ (c₀′/c₀ − 2 c₁′/c₁).

This adjustment fixes three coordinates exactly. Least squares may change all four. To obtain its residual, project the adjusted derivative orthogonally off the nuisance span. The discarded adjustment itself belongs to that span. At zero tilt the contrast is already perpendicular to it. The projection onto the span varies smoothly and has length O(d) on the unit contrast. The remaining length is therefore √(1 − O(d²)) = 1 + O(d²), leaving the displayed leading term unchanged.

## Numerical check

| Roughness | K | Largest relative discrepancy at d = 0.001 | At d = 0.00001 |
|---|---:|---:|---:|
| 0.2 | −66.67144 | 0.000116 | 1.16 × 10⁻⁸ |
| 0.4 | −5.24988 | 0.00000792 | 7.92 × 10⁻¹⁰ |
| 0.8 | −0.57736 | 0.0000000900 | 8.99 × 10⁻¹² |

These maxima use the three non-diagonal directions in the [plan](RingSlopePlan.md). Their azimuth factors are 1, 7/25 and 41/841. Every diagonal residual was below 10⁻³⁰. The [check](ring_slope.py) uses centered perturbations of the complete scalar response and a high-precision projection. The [full results](ring-slope.txt) include the intermediate tilt. No measured image or fitted network was used.
