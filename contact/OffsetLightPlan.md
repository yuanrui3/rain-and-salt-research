# Does storage error dominate the diffuse response to the common offset?

The [threshold sweep](OffsetPhaseResults.md) counted code changes. Here the target is the change in a linear lighting contrast caused by the same depth offset. Freeze before scoring any fitted response. Use every [original seven-second branch](OffsetMaterialPlan.md) in both orders and both evaluators. No refit, alternate phases or site selection. This retrospective test isolates normal direction. It excludes roughness, specular light, shadows, display mapping and human visibility.

## Paired signal and error

Use the original unit normals and, separately, the [A encoding](NormalCellsPlan.md) with exact half-up rounding, decoding and normalization per branch. Let D be stamped minus omitted at the offset setting minus that same contrast at baseline, computed on continuous normals. Let Q be the corresponding vector using decoded normals. Normalize individual normals only. Measure the signal D and the storage error Q−D, keeping their sign before projection.

A single unit lamp illuminates all branches and sites. Average uniformly in solid angle over directions within 45 degrees of +z. The scalar response is max(0, n·lamp) with unit scale. Require every branch normal to satisfy (n_z − hypot(n_x,n_y))/√2 > 10⁻¹², including after decoding. This lower bound ensures the clamp is inactive throughout. Report the minimum bound per material and order. Stop on failure.

For vector v the mean squared projection is a(v_x²+v_y²)+b v_z², with c = 1/√2, b = (1+c+c²)/3 and a = (1−b)/2. Indeed z is uniform on [c,1], and azimuthal symmetry cancels cross terms and splits the remaining weight equally. Average over the 73 inside sites then take the square root. This measures a common lamp averaged over directions, without optimizing a separate light for each site.

## Decision and independent checks

Report RMS for D, Q and Q−D, and the signed RMS error minus RMS signal (difference of two nonnegative RMS values), each to twelve decimals. Storage error dominates if its RMS exceeds signal RMS by more than 10⁻¹². Require dominance in both orders for the primary neural criterion. Keep misses. Report analytic and constant-normal linear controls separately. Do not divide by a vanishing signal. Require zero outside the ellipse and zero linear effects within 10⁻¹².

For both evaluator implementations check byte codes by integer ratios. Compare each metric to direct clamped branch shading at the two Gauss nodes z=(1+c)/2 ± (1−c)/(2√3) crossed with four equally spaced azimuths starting at zero, all eight equally weighted. This quadrature integrates the quadratic exactly after the azimuth average. Check every site's mean squares and aggregate RMS within 10⁻¹², and verify zero-offset cancellation and opposite signs on exchanging settings. Stop on numerical check failure. Report both evaluators and any decision disagreement, retaining the original as primary. Test on invented vectors before scoring.
