# Three rings recover formal rank, but narrow spacing can still fail the camera screen

This retrospective diagnostic uses invented directions and the [original derivative screen](Plan.md). Keep the observer vertical, the surface normal vertical and the total at 12 lights. Compare one regular ring at 37°, two at 37° ± δ, or three at 37° and 37° ± δ. Use equal counts per ring and start each uniform azimuth grid at zero. The tested spacings were 0.01°, 0.1°, 1° and 10°. All angles are measured from vertical.

Divide the first three derivatives on a ring by the positive cosine of the incidence angle θ. At exponent p the row becomes

    (1, t, t log(t)/2),    t = cos(θ/2)^p.

The last coordinate is strictly convex in t. Thus one, two and three distinct zeniths give respectively one, two and three independent brightness and width columns. Tilts supply two more independent columns. Their azimuthal sine and cosine terms sum to zero on each regular ring and have positive amplitudes in these layouts. The resulting exact ranks are 3, 4 and 5.

## What remains of the width signal?

The existing numerical screen counts a singular value only if it exceeds 10⁻⁸ times the largest singular value of the full five-column matrix. All three powers passed with three rings at 0.1°, 1° and 10° spacing. All three failed at 0.01°. At that spacing every full matrix had numerical rank four, and adding width to brightness left the rank at two.

| Exponent | Smallest / largest singular value at 0.01° | Relative width residual at 0.01° | Relative width residual at 10° |
|---|---:|---:|---:|
| 4 | 8.7841 × 10⁻¹⁰ | 1.5149 × 10⁻⁸ | 0.01493 |
| 16 | 9.7328 × 10⁻⁹ | 6.0598 × 10⁻⁸ | 0.06210 |
| 64 | 8.8193 × 10⁻⁹ | 2.4239 × 10⁻⁷ | 0.08485 |

The residual is the fraction of the log-exponent derivative norm remaining after orthogonal projection away from diffuse and highlight brightness. This is a ratio of lengths. It differs from a singular value ratio. It does not account for sensor noise, clipping, exposure changes, unknown geometry or misregistration. The experiment does not resolve the earlier exclusion of measured clay.

## Why narrowing the rings hurts

At θ = 37° let f(t) = t log(t)/2. The tangent line lies in the brightness span. The remaining second-order term for offsets −δ, 0, δ in radians is proportional to (1,0,1) with coefficient t′² δ²/(4t), before incidence scaling. In the limit the unit direction orthogonal to the two brightness vectors is ±(1,−2,1)/√6. The common incidence factor cancels against the original column norm. Using t′/t = −p tan(θ/2)/2 gives the leading relative residual

    p² tan²(θ/2) δ² / (4 √18 |log t|).

At 0.01° the largest relative discrepancy from this leading term across the three powers was below 1.75 × 10⁻⁶. It fell below 1.75 × 10⁻⁸ at 0.001° and 1.75 × 10⁻¹⁰ at 0.0001°. At 10° and power 64 the discrepancy was about 65% of the leading term. The approximation is local.

An independent calculation uses three rows because each zenith is repeated equally. It takes the absolute dot product of the width vector with the normalized cross product of the two brightness vectors. Relative deviations from the 12 printed least-squares estimates were below 1.83 × 10⁻⁸. Two working precisions agreed to within 10⁻³² in absolute residual and relative discrepancy. These are numerical cross-checks, not interval proofs.

## Separate sensitivity to units

In a follow-up, changing the two infinitesimal tilt coordinates at zero from radians to degrees left all 12 triple-ring rank triples unchanged. The brightness and width block was identical and determined the largest singular value under both conventions. The two tilt columns remained above threshold. The full cutoff changed by less than 10⁻¹³ relatively in the numerical calculation. This negative result does not imply invariance under general rescaling.

## Reproduction

From the repository root run `python -B drying/check_rings.py` and `python -B drying/scale.py`. The first checks the [direction sweep](rings.py), this table and the [independent decimal projection](projection.py). The second checks sensitivity to the tilt units. The reported deviations compare the decimal calculation to the recorded nine-significant-digit estimates. The replay allows 10⁻⁶ relative deviation from the decimal projection across numerical libraries. No experimental scans are required.
