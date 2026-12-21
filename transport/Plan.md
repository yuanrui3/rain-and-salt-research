# Where does the measured grain end up?

This is a source-based calculation for a hypothetical surface, using published fit coefficients. We know that surface grains moved outwards and upwards in the source experiments. We set this comparison before evaluating how converting initial coordinates to final ones changes the slope. No new trials or captured assets.

## Source and interpretation

[Neiderbach et al., §§2–3 and Tables 1, 4 and 5](https://arxiv.org/pdf/2207.02897#page=10) tracked grains after an impact on sand. The horizontal coordinate of the fits is **initial** radius. Their final radial and vertical displacements come from separately fitted curves. Section 3.1 describes grains starting 7 to 14 cm from impact. The authors restrict displayed tracks to times before ejecta obscure or disturb them. The measurements cannot tell us an equilibrium elevation map or a time of release from local pressure.

For a controlled calculation assume an initially flat, continuous, axisymmetric sheet. Assume that both fitted components give displacements of that sheet at the same instant, with no change in which grains are visible. Neither the data nor the fits guarantee these assumptions. We use the published nominal numbers as fixed mathematical inputs, without independent error bars or pooling grains. Do not combine separate peaks as a simultaneous state.

With initial radius r in cm and R = 5.5 cm, let u and h be outward and upward final displacement in cm. Use both published families.

| Family | u(r) | h(r) |
|---|---|---|
| Power | 0.66 (r/R)^(−4.04) | 0.26 (r/R)^(−3.25) |
| Exponential | 0.54 exp(−(r−R)/(0.37R)) | 0.25 exp(−(r−R)/(0.42R)) |

## Three readings at a fixed site

For each family, prove that x(r) = r + u(r) increases on [7, 14] by bounding its derivative at 7 and showing that u is convex. Withhold any query outside either image or the initial interval. At each x in {7.5, 8, 9, 10, 11, 12, 13, 13.5} cm, invert x(r) and compare

1. moving each grain and accounting for spatial compression, s = h′(r)/(1+u′(r)),
2. moving each grain but keeping the original slope, a = h′(r),
3. storing the vertical curve as a height at the original map coordinate, b = h′(x).

For each row report r, x−r, 1+u′, h(r)−h(x), and the normal tilt in degrees for s, a and b, using atan of absolute slope. Report how much of the angle difference between s and b is lost between s and a. No fractions for zero denominators. These are geometric normals, without a reflectance law.

The main diagnostic compares **ignoring transport** (tilt difference s versus b within a family) to **changing fit** (absolute tilt difference between the two s estimates at the same x). Report each family separately. Count neither family as sufficient for a robust ordering unless both agree. Preserve reversals, unresolved cases and ties within 10⁻⁹ degrees. Interpret only the listed radii. Do not infer how often any effect occurs in a game or real sand.

## Independent checks

Use bracketed inversion and analytic derivatives. Independently check inversion by iterating r ← x − u(r) and slopes by symmetric secants of the moved curve. Verify the relation of the radial tangent to the normalized cross product of radial and azimuthal surface tangents. Require 10⁻¹² cm absolute agreement in radius and 10⁻⁹ in slope and degrees. Reject folds and out-of-domain queries. Test zero transport, pure translation, linear compression, a flat patch and a case where the inverse exists but fixed-point iteration need not converge. Withhold results on failure.

The point of this calculation is to distinguish a moving grain from a fixed site. Surface particle tracking can document persistent change after a peak. This source lacks a synchronized no-contact branch, clearance record, storage log and independent shading normals for the comparison proposed here.
