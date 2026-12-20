# How much does the snow comparison depend on a flat normal?

## Question before calculating the tilt bounds

A material model attached to a surface can change its local normal. It cannot freely choose a different normal for each camera observing that same location. Does the [earlier contradiction between two snow readings](../cross-view/Results.md) survive a **single common normal** allowed to tilt up to 2° from vertical?

This is a retrospective sensitivity check. We selected these directions in the earlier analysis and know the measured ratios. We now vary the normal only. Use nominal point rays, with no [finite aperture](../receiver/Results.md), changing weights, footprint change or new alignment fit. We have no measurement of normal uncertainty. The tilt limits are invented stress levels.

## Fixed comparison

Use the archived [700 nm bounds](../cross-view/bounds.txt) for S1, S2 and S3. Check the selected pair, 294 comparisons, equality of the archived discrepancy endpoints r and a nominal family ceiling of exactly one. Recover measured A/B as (1+r)/(1−r). Use the same [source geometry and attribution](../snow-angle/Plan.md#source-and-geometry), derived from [Dumont et al. (2021), PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Do not select other directions or rescore the original files.

Keep the outward light at zenith 30°, azimuth 0°. The view directions are A at (45°, 0°) and B at (70°, 60°). Use a right-handed frame with the light in the positive x half-plane. Test 0°, 1°, 2° and 5° circular tilt limits. A specimen may have its own material and orientation. For each specimen every component shares the same normal in both views. This is a test of two predicted reflectance factors under a specified local law. It does not include direction-dependent corrections from a separate geometric normal.

## Model and bound

Keep the [GGX distribution, separable Smith masking, Schlick term and constant diffuse response](../cross-view/Plan.md). In the earlier ratio substitute u = n·light, vᵢ = n·viewᵢ and Hᵢ = (n·halfᵢ)² for the same n. The cosine cᵢ between light and view does not change. Check u, vᵢ and Hᵢ strictly between zero and one. With Tᵢ = (1−sqrt((1+cᵢ)/2))⁵ check T_A < T_B. The largest Fresnel ratio over F₀ in [0,1] is then one at F₀ = 1. This generous family can exclude a model but does not specify the Fresnel response of actual snow.

For a = α² in (0,1], set

    Pᵢ = (1−Hᵢ+aHᵢ)² (vᵢ + sqrt(vᵢ² + a(1−vᵢ²))).

For fixed tilt and width the largest lobe ratio is P_B/P_A. The light-side factor cancels because the normal is shared. Nonnegative mixing cannot exceed the largest component ratio. Include one for the constant diffuse term and the limiting ratio at a = 0 by continuity.

## Predeclared enclosure

Write n = (x,y,sqrt(1−x²−y²)) with x²+y² ≤ sin² γ for tilt limit γ. Reuse the [receiver interval arithmetic](../receiver/cone.py), 39 decimal places, including the same 12 by 12 disk cover and axial bounds, this time for the normal. For every retained box compute both projections in that box. Never combine unrelated boxes. Use 2,048 equal intervals in a. For an upper bound divide the upper P_B at the right endpoint by the lower P_A at the left endpoint. P increases with a and v and decreases with H. For a lower witness evaluate the vertical normal and 16 equally spaced bearings beginning at zero at 99% of the tilt limit, each at all 2,049 width endpoints. Reverse the rounding for the lower ratio. Include diffuse in both bounds. Keep the first maximizing witness and upper box in enumeration order on strict improvement. Do not refine after scoring.

## Decisions and controls

Let [L,U] bracket the maximum model ratio and let D be measured A/B multiplied by (1−t)/(1+t). Exclude if U < D. Report compatibility for this pair if D ≤ 1 or L > D. Otherwise leave the decision unresolved. A strict lower witness at zero width extends to a positive width by continuity. A diffuse contribution can move a higher ratio down to the required level. The primary question is whether **all three are excluded at t = 5% and γ = 2°**. Report every specimen at 1%, 2% and 5% for all four tilt limits, including unresolved cases. Give bounds for the minimum relative error of the pair, allowing a common free scale. One compatible pair cannot establish a fit to a full sweep.

Before interpreting the results, reproduce the nominal ceiling exactly. Check projection enclosures against independent unit-vector calculations on the vertical axis, the disk rim and interior rings. Check the lower witness with a direct GGX evaluation for positive widths and the cancelled limit for width zero. Compare both bounds with a separate floating implementation to absolute tolerance 10⁻⁹. Test reversal of the transverse axis, fixed-scale invariance, inequality direction at equality, a deliberately inconsistent target and one common normal across both views. For nested tilt caps reject disjoint bounds implying a decreasing true maximum. Stop interpretation on any failed check. Publish this plan before computing the bounds or combining them with observations.

## Boundary control

An invented zero-tolerance check exposed a limitation in the earlier [decision verifier](../receiver/study.py). Clipping the required relative error at zero can turn a strict crossing into an apparent equality. For an observed ratio 3/2 and a lower witness of 2, the classifier correctly allows the pair at zero tolerance, but the verifier had rejected its answer. The verifier now checks the sign before treating a zero as equality. The classifier, archived inputs and positive scoring thresholds are unchanged. The [regression test](../receiver/test_study.py) covers an interior crossing, equality and exclusion.
