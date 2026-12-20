# Would height-correlated Smith masking explain the snow ratio?

**The same upper bounds hold for the selected pair.** At 700 nm the [three measured ratios](../cross-view/Results.md) exceeded what a flat mixture could reproduce at nominal angles. That comparison used separable masking. Adding height-correlated masking as a second option for every lobe cannot increase the largest attainable ratio for these two views. This follows from their geometry and requires no additional measurements.

## The more grazing view gains at least as much

Use the original [flat isotropic GGX model](../cross-view/Plan.md) with one fixed incident direction, positive widths, fixed nonnegative mixture weights and a constant diffuse term. Keep the same Schlick Fresnel law and change only the masking factor. View A has zenith 45° and relative azimuth 0°. View B has zenith 70° and relative azimuth 60°. The light has zenith 30°. Even with the [largest detector half-angle](Plan.md), every ray in A has a smaller zenith than every ray in B since 47.05° < 67.95°.

For one width α, let x = Λ(30°) and y = Λ(θ) for a viewing zenith θ. The isotropic GGX expression Λ(θ) = (√(1 + α² tan² θ) − 1)/2 increases with zenith in the upper hemisphere. In this reflection geometry the two Smith terms in [Heitz (2014), equations 98 and 99](https://jcgt.org/published/0003/02/03/paper.pdf#page=44) reduce to

    G_separate = 1 / ((1+x)(1+y))
    G_height   = 1 / (1+x+y).

The factor by which the brightness of this lobe changes is

    H(y) = G_height / G_separate = 1 + xy/(1+x+y).

Its derivative is x(1+x)/(1+x+y)² ≥ 0. Therefore the largest multiplier in A is at most the smallest multiplier in B. This is about fractional changes. The absolute change need not be larger in B.

## Why this survives detector averaging

Let S and T be the original and height-correlated responses of one lobe. Choose h between the two multiplier ranges. Pointwise T ≤ h S on A and T ≥ h S on B. Average separately using any fixed nonnegative normalized detector weights for each view. Then

    mean_A(T) / mean_B(T) ≤ mean_A(S) / mean_B(S).

The factor h may depend on width. For a mixture, use the fact that its ratio is an average of the component ratios weighted by their contributions in B. Every component is bounded by the best separable ratio, including diffuse with ratio one. Since the expanded family still contains every separable choice, **the supremum is unchanged**. This also holds when optimizing over the same set of permitted detector weights. The argument does not compare a particular mixture before and after switching all its lobes. Their relative contributions in B can change.

**If the common normal is uncertain**, tilting it by at most δ degrees can change each ray's zenith by at most δ by the spherical triangle inequality. The multiplier ordering therefore survives any shared tilt up to (67.95° − 47.05°)/2 = 10.45°. This extends the comparison between masking laws alone. The numerical bounds for the flat surface below cannot be applied to tilted surfaces without recomputing the separable model.

## What follows for the measurements

* At the nominal directions the upper bound remains one. Each specimen still requires a relative adjustment above 6.4% to at least one reading.
* With [unrestricted weights](Results.md) at 2.05°, the 1% exclusions persist. The earlier 5% compatibility examples remain available in the expanded family because it includes separable masking.
* With [opposite rays equally weighted](../aperture-balance/Results.md) or [mean offset zero](../centroid/Results.md), all three 5% exclusions persist.

## What if only the height-correlated law is available?

The exclusions still hold. Compatibility examples need a separate check. For any ray, 1 ≤ H ≤ 1+x. Thus switching a lobe to the height-correlated form retains at least 1/(1+x) of its original A/B ratio. Two earlier constructions have enough margin.

* **Unrestricted detector, flat normal.** The [positive-width example](check_results.py) uses squared width 1/2048 at 30° incidence. Since √(1+t) ≤ 1+t/2 and tan² 30° = 1/3, x ≤ 1/24576. The original ratio exceeds 1.05494. The new ratio therefore exceeds 1.05489, above 19/21 times each observed ratio. This last multiplier allows the A reading to fall 5% and B to rise 5%.
* **Point rays, one tilted normal.** The [2° tilt construction](../normal-tilt/Results.md) uses a common 1.98° tilt. Its separable ratio in the limit of vanishing width exceeds 1.06259. The multiplier tends to one in both views as width tends to zero, so the same strict inequality holds for some positive width. The upper bound from the tilted study also transfers because the zeniths remain ordered. Its three 1% exclusions persist.

In both cases the tolerated lower ratio exceeds one. Mixing with constant diffuse reflection can lower the constructed ratio to this target, and a free common scale then matches the adjusted pair. These are two separate compatibility arguments. Neither uses one set of parameters for the entire sweep.

Reversing the ratio, overlapping the zenith ranges, changing the light distribution or allowing directional correlation would require a new argument. These are deductions from one previously selected pair per specimen. They identify neither the cause of the discrepancy nor an advantage for a learned material.

Run `python receiver/test_smith.py` with NumPy and assertions enabled. The test checks the multiplier identity and compares it with direct projected visibility calculations. An independent calculation with three-dimensional vectors checks the two compatibility examples. The test also rechecks the detector and tilt conclusions against the archived rational bounds. The [original attribution and measurement checks](../cross-view/Results.md#reproduction) apply.
