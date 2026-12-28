# Separating two roughness ranges with a fifth lamp

Under the [same synthetic response](RingPair.md), average the four ring readings and divide by the vertical reading. This cancels an unknown common positive gain at each site. For **every azimuth** and tangent length at most 0.1, we obtain these conservative bounds.

| Roughness | Mean ring brightness / vertical brightness |
|---|---:|
| 0.2 through 0.4 | At most 0.615797 |
| 0.6 through 0.8 | At least 0.705000 |

Even if every reading has an independent relative error of up to 2%, the ranges remain separated. The calculation leaves a gap between the two roughness bands by design. It does not recover the exact roughness or normal.

## Bounding an opposing pair

Let z be the positive vertical component of the normal and t = x/z for the horizontal pair, or y/z for the other pair. Write p = 2/r² − 2, k = z^p and

    f(t,p) = (0.8 + 0.6t) ((3 + t)/√10)^p
    C(t,p) = [f(t,p) + f(−t,p)]/2.

The mean of that pair divided by the vertical lamp is

    (0.24 + 0.5 k C) / (0.3 + 0.5 k).

Here |t| ≤ 1/√99, both bases are below one and C < 0.8. Thus the ratio increases with C and decreases with k. For p ≥ 1, f is convex in t because the product rule gives a nonnegative second derivative. Its even average C is minimized at zero and increases with |t|. C decreases with p.

For the first band, in each exponent interval [a,b] we use C(1/√99,a) as an upper bound and 0.99^(b/2) as a lower bound on k. The largest bound occurs in [10.5,12]. For the second band, every exponent is below four, so C ≥ C(0,4) = 0.8 × 0.9² and k ≤ 1. Both pair bounds apply to their average. Relaxing the shared slope constraint and separating k from C can widen the bounds.

## Relative errors

For per-reading errors bounded in magnitude by e < 1 relative to each signal, the ratio changes by a factor between 1/F and F, with F = (1 + e)/(1 − e). Opposite signs for the ring and vertical readings attain these factors. If U and L are the upper and lower bounds above, separation follows from U F < L/F. Equivalently e must be below (√(L/U) − 1)/(√(L/U) + 1) for this certificate. The unrounded bounds certify 3.38%.

| Maximum error | Lower bound on remaining gap | Certified |
|---|---:|---|
| 1% | 0.062802 | Yes |
| 2% | 0.036421 | Yes |
| 5% | −0.042761 | No |

A negative lower bound leaves overlap unresolved. No distributional assumption about the errors is needed.

The [calculation](ring_bands.py) uses rational enclosures, then checks 1,980 grid rows including repeated endpoints against the original four-light shader and an independent vertical formula. The grid checks implementation. The inequalities cover the continuous domain. No physical calibration or captured surface enters the comparison.

[Plan](RingBandsPlan.md) · [All interval bounds](ring-bands.txt)

[Sharp scalar threshold and a five-lamp collision](RingGap.md) resolve the 5% case.
