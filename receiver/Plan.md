# Does the snow discrepancy survive a finite detector aperture?

The [nominal result](../cross-view/Results.md) uses one ray per viewing direction. The [2021 experiment, §2.3](https://tc.copernicus.org/articles/15/3921/2021/) reports a 2.05° sensor field of view. The instrument description it cites, [Dumont et al. (2010), §4.1](https://acp.copernicus.org/articles/10/2507/2010/acp-10-2507-2010.pdf#page=3), specifies 2.05° as a **half-angle** and describes a footprint that changes with view. We use that half-angle as a sensitivity case. We have no measured response kernel for these scans.

Freeze the previously selected 700 nm comparison A (45°, 0°) versus B (70°, 60°), zenith then relative azimuth, at 30° incidence. No new search over pairs. Use only the three published [nominal ratios encoded as exact discrepancies](../cross-view/bounds.txt), with the same [source attribution](../cross-view/Results.md#reproduction). Recover each ratio from (1+r)/(1−r) only after verifying that both endpoints coincide, the maximizing angles match, and the original family ratio bound is exactly one. These are the same specimens on which we found the discrepancy. This is a retrospective sensitivity analysis.

## Model

Keep the previous [reflection family](../cross-view/Plan.md), flat normal, point source, fixed spectrum, homogeneous material and common calibration. For each nominal direction independently allow **any** normalized nonnegative average of rays in a spherical cap. This includes a point mass on one ray. Unknown spatial variation, nonuniform illumination, reference errors and actual detector weights remain outside the test. Compare half-angles 0°, 1.025° as an intermediate sensitivity and 2.05° as primary.

An upper bound M on the ratio for every choice of ray in A and ray in B also holds for their averages. Integrate the inequality L(A) ≤ M L(B) over the product of the two probability measures. Summing nonnegative lobes preserves this bound.

## Fixed computation

Use tangent axes in order of increasing viewing zenith and increasing azimuth at each nominal unit vector n. Every cap ray has coordinates

    w = sqrt(1−x²−y²) n + x e₁ + y e₂,    x²+y² ≤ sin² γ.

Use a 12 by 12 equal grid on the bounding square of each disk. Discard cells proved disjoint, include all uncertain boundary cells and bound the axial coefficient by both the square root and cos γ. Work with outward integer intervals of at least 30 decimal places, including trigonometric constants. For each retained cell enclose v, c, H and T as in the earlier design. Require T on A to be below T on B for every cell, so the maximum Fresnel ratio is one. Stop on failure or any invalid denominator.

For squared width a, put P = (1−H+aH)² (v + sqrt(v²+a(1−v²))). The non-Fresnel response is proportional to 1/P. This denominator increases with a and v and decreases with H on the relevant domain. Use 2,048 equal intervals in a. For each interval, divide the largest upper P in B at the right endpoint by the smallest lower P in A at the left endpoint. Take the maximum over intervals and one for constant diffuse. Retain the zero-width endpoint by continuity of the ratio. The upper bound deliberately relaxes dependencies. It need not be attainable.

For each radius also construct a lower bound on the supremum by evaluating the centre and 16 equally spaced tangent bearings at 99% of that angular radius in both caps. Use conservative enclosures for these rays and check that each lies inside its cap. For the zero-radius control use only the centre. Use the same endpoint grid in a, f = 1 and constant diffuse. Bracket the maximum permissible ratio by these lower and upper bounds. Report both and map them into an interval for the pairwise minimum fractional discrepancy as before.

The primary question is whether the upper bound on the family ratio still rules out all three printed ratios at 5% for 2.05°. For each specimen, radius and threshold 1%, 2%, 5%, distinguish exclusion by the upper bound, compatibility for this pair under the relaxed weighting model demonstrated by a strict lower witness, and unresolved. At equality use the constant response only when it suffices. Do not treat a loose upper bound as evidence the detector caused the mismatch. No mesh changes or alternate pairs after scoring.

Specifically, for measured ratio R > 1 and tolerance t, the smallest acceptable model ratio is D = R(1−t)/(1+t). Denote the bounds on the supremum by L and U. If U < D, report excluded. If D ≤ 1 or L > D, report compatible for this pair only. An allowed diffuse component can mix a ratio above D continuously down to one. A strict witness approached at zero width can also be reached above D at positive width by continuity. Otherwise report unresolved. Use exact rational comparisons.

Reproduce the zero-angle bound exactly. Check the direction transformation with independent floating point vectors, all cell enclosures on interior and rim samples and a second evaluation of the width extrema. Verify the lower witness, threshold decisions and arithmetic independently. Require absolute agreement to 10⁻⁹ on the ratio bounds and stop interpretation on disagreement. Include flat, reversed, scaled and deliberately contradictory synthetic readings. Publish this design before combining the cone bounds with measured ratios.
