# A centred edge can miss a large change in sampling

**A black and white edge through the aim point gives identical readings from two opposite views under uniform angular sensitivity. A different static pattern can change the same readings by 40.40% of the signal range.** This is a worst case in an ideal model with 50° tilt and a 12.5° half-angle. It illustrates why a single calibration edge cannot certify the match of two spatial averages.

![The centre step gives a tie. Selecting the left overlap and the exclusive right patch instead gives 40.40% contrast.](angular.svg)

## Change only the weights

Use the fixed 10 cm working distance and flat sample in the [probe geometry example](Cone.md). Both footprints fit in the 10 cm diameter tray at all six tilts below. Compare two assumptions on the same cone.

* Weight equal areas of the sample equally. A step from zero to one across the centre line perpendicular to the tilt direction attains the worst difference.
* Give equal weight to equal solid angles at the receiver. That same step gives zero difference. The two cone halves have equal angular mass, although their projections on the sample have unequal areas.

Here total variation (TV) is the largest possible absolute reading difference for a single static scalar field in [0,1]. Each column below allows its own worst field. It need not be a typical soil texture or the same pattern across rows.

| Tilt | Uniform area TV | Uniform solid angle TV | Centred step, solid angle |
|---:|---:|---:|---:|
| 0° | 0.0000 | 0.0000 | 0 |
| 10° | 0.0498 | 0.0883 | 0 |
| 20° | 0.1026 | 0.1676 | 0 |
| 30° | 0.1625 | 0.2436 | 0 |
| 40° | 0.2355 | 0.3207 | 0 |
| 50° | 0.3324 | 0.4040 | 0 |

## Which pattern attains the difference?

Put the two receivers at horizontal coordinates −d sin θ and +d sin θ, both at height d cos θ. Their axes meet at x = y = 0. Call the first view P. Its footprint extends farther to the right. In the shared part on the right, P is farther from each point. With uniform angular response the weight per unit area is proportional to height divided by the cube of the distance to the point. Thus P puts less weight there than the opposite view Q.

The extra patch on the right seen only by P carries mass E under P. Both views put mass 1/2 on the whole right half. The deficit of P in the shared part on the right must therefore also be E. Reflecting across the centre line exchanges P and Q. A field equal to one on the right exclusive patch and the left shared patch, and zero elsewhere, selects every positive density difference. Its contrast is 2E. This equals TV.

## Calculation in ray coordinates

Let α be the cone half-angle, t = tan α, and θ the tilt. Require θ + α < 90°. Write the tangent coordinates of a ray in P as (u,v) = r (cos β, sin β), with r at most t. Its intersection with the plane is

    x = d u / (cos θ − u sin θ)
    y = d v cos θ / (cos θ − u sin θ).

Inverting the reflected projection shows the ray hits a point beyond Q on the right when

    r > t / (1 + 2t tan θ cos β),    −π/2 ≤ β ≤ π/2.

Write F(r) = 1 − 1/√(1 + r²). Integrating solid angle from the axis out to radius r gives 2π F(r). Denote the threshold above by ρ. The exclusive mass doubled is

    TV = (2/π) ∫ from 0 to π/2 of [1 − F(ρ)/F(t)] dβ.

The [independent plane calculation](angular.py) integrates the projected density over the right half of each ellipse. The two calculations agree within 10⁻¹⁰ for the six tilts at both mounting distances on an unbounded plane. The tray interpretation here uses only fixed axial distance.

## How much response calibration is enough?

For this specific geometry, the uniform solid angle result is also a sharp upper bound for **the same radially nonincreasing sensitivity per solid angle in both views**, provided α ≤ 60°. Such a profile is a mixture of uniform sub-cones. Indeed, its positive level sets are concentric caps. Integrating their indicator functions and normalizing by the total mass yields the mixture with weights proportional to cap area in solid angle. Total variation of two mixtures with common weights cannot exceed their weighted mean TV by the triangle inequality.

To see why the widest cone gives the largest TV, hold β fixed. Since 1/ρ = 1/t + 2 tan θ cos β, the derivative of log(F(ρ)/F(t)) with respect to t has the sign of g(ρ) − g(t), where g(r) = r² F′(r)/F(r). For r = tan φ, g(r) = sin φ (1 + cos φ). Its derivative in φ is cos φ + cos(2φ), nonnegative through 60°. Thus the integrand grows or stays constant as the opening increases. The uniform full cone attains the upper bound.

For example, choose a 5% allowance purely to illustrate how to use the bound. At 50° tilt, a 0.98° half-angle keeps the worst contrast below 5%. At 1° a uniform cone already exceeds 5%. Upper and lower rectangle sums with 8,192 intervals verify these inequalities. These are angular half-widths. They do not specify an instrument setting or a perceptual threshold.

The bound requires the stated symmetry, common weighting, fixed geometry, complete footprint and one view-independent field. A directional highlight, a displaced optical axis, background contamination, clipping or wavelength-dependent response differences require a separate measurement model. For a material comparison record the calibrated response and evaluate both predictions over that support. A matching centred step alone is insufficient.

Run `python -B observability/angular.py` for [the table values](angular.txt) and `python -B observability/test_angular.py` for [the checks](test_angular.py). These include 64 additional constructed configurations. The calculation uses no camera frames or measured soil properties. The [figure script](angular_figure.py) uses the same geometry.
