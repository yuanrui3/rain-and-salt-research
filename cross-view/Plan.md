# Can the same flat material explain several viewing zeniths?

The [joint shape check](../joint-shape/Results.md) lets each sweep have its own shape. A material fixed to one surface must obey further restrictions across viewing angles. We test whether two readings can already be incompatible with **every** nonnegative mixture of the specified flat GGX lobes and a constant diffuse term, even if different lobes have different widths and Fresnel parameters. This is a retrospective test chosen after inspecting those same scans. It fits no material and reserves no new test set.

## A necessary bound for a pair

Use the same flat normal, outward light and view directions, fixed incidence, positive BRF scale, [isotropic GGX and separable Smith terms](https://www.graphics.cornell.edu/~bjw/microfacetbsdf.pdf#page=7) (Walter et al., equations 33–34) and [Schlick approximation](https://doi.org/10.1111/1467-8659.1330233) as [before](../snow-angle/Plan.md). Keep the normal, weights, widths and Fresnel parameters fixed across directions within each sample and wavelength. Let a = α² with 0 < a ≤ 1. For view i let vᵢ be its zenith cosine, u the light zenith cosine, cᵢ the dot product between light and view and

    Hᵢ = (u+vᵢ)² / (2+2cᵢ)
    Tᵢ = (1 − sqrt((1+cᵢ)/2))⁵
    Bᵢ(a) = 1 − Hᵢ + a Hᵢ
    Cᵢ(a) = vᵢ + sqrt(vᵢ² + a(1−vᵢ²)).

Canceling the common factors gives the brightness ratio for a single lobe, with 0 ≤ f = F₀ ≤ 1,

    Lᵢ / Lⱼ = (Bⱼ/Bᵢ)² (Cⱼ/Cᵢ) (f+(1−f)Tᵢ)/(f+(1−f)Tⱼ).

The retained zeniths are all different from the illumination zenith. Thus H < 1 and T > 0. All denominator terms are positive, and the ratio extends continuously to the limit a = 0 after cancellation. Include this limit when bounding the supremum. The last factor is a ratio of affine functions. Its maximum is max(1,Tᵢ/Tⱼ). Include the constant ratio 1 for diffuse. A nonzero mixture has a ratio equal to a weighted average of component ratios, weighted by each contribution to the denominator. The bound therefore holds for any nonnegative sum.

The B ratio is monotone in a. For the C ratio, write Rᵢ = sqrt(vᵢ² + a(1−vᵢ²)). Then

    d log(Cⱼ/Cᵢ)/da = (vᵢ/Rᵢ − vⱼ/Rⱼ) / (2a).

Its sign is fixed by the ordering of the zenith cosines for a > 0. Thus each factor reaches its maximum at an endpoint on any subinterval. The product may have an interior maximum. Partition [0,1] into 2,048 equal intervals. On each, multiply the separate endpoint maxima for an upper bound. Use actual endpoint products as lower bounds. Take maxima across intervals and include the Fresnel and constant alternatives. This brackets the supremum Mᵢⱼ over the continuous family. It does not restrict the material to discrete roughness levels.

For positive printed factors y, a fractional tolerance r must permit (1−r)yᵢ ≤ Mᵢⱼ(1+r)yⱼ. Evaluate

    max(0, (yᵢ−Mᵢⱼ yⱼ)/(yᵢ+Mᵢⱼ yⱼ))

at the upper and lower limits of Mᵢⱼ, in that order, to enclose this pair's lower bound on error. A zero prediction everywhere cannot explain a positive reading at any tolerance below one. No shared solution follows from passing all pairs.

## Comparison fixed before cross-view scores

Retain the [original scans, attribution, units, masks and four bands](../snow-angle/Results.md#verification-and-provenance) and the [joint test](../joint-shape/Plan.md). Consider all ordered pairs from different **complete** viewing zeniths of the same specimen at the same wavelength. Include all 49 azimuth combinations for each ordered pair of sweeps. Never compare wavelengths or specimens. Retain three specimens per band, three complete sweeps per specimen at 700 and 900 nm, two each at 1300 and 1500 nm. List the 18 omitted sweeps and the directions responsible. Stop on changed coverage.

For each of the 12 groups report pair count, the strongest pair bound as an interval, the first maximizing lower-bound witness in ascending (zenith, azimuth, zenith, azimuth) order, and the largest previous joint bound across the same sweeps. Report strict exceedances at 1%, 2% and 5%. A lower endpoint above the threshold rules the family out. An upper endpoint at or below the threshold gives no pairwise rejection. Label every other case unresolved. Do not change the mesh after seeing outcomes. The primary question is whether any 700 nm specimen newly rules out the family at 1% even though every individual sweep passed the joint shape check. The infrared bands are separate diagnostics.

Use outward-rounded integer intervals with at least 30 decimal places, including angle construction and square roots. Verify every directed geometry bound on a distinct grid of intermediate widths with independently computed vectors and direct light responses, including endpoint Fresnel choices. Check constants, a synthetic mixture, a deliberate contradiction, identical views, direction reversal, small values and scaling. Compare all strongest-pair intervals to a second calculation of the same bounds to absolute tolerance 10⁻¹⁰, requiring identical threshold decisions. Check that every upper bound dominates its lower bound. Stop interpretation on disagreement.

No inference about sensor error, volumetric causes, different microscopic sampling footprints, tilted normals, other masking laws, a particular engine or perceived realism. No data-dependent width, Fresnel or witness selection beyond the reported maxima.
