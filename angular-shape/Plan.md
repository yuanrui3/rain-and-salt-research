# A stronger test of the angular shape of a snow shader

All nine complete [red sweeps](../snow-angle/Results.md) allowed a nondecreasing response within 1%. That test ignored the spacing between viewing directions. Here we keep the same flat normal and ask what restrictions remain when the shader has to follow the same law across an entire sweep. The first-order results, maximizing pairs and source scans have already been inspected. This is a follow-up on the same specimens, with no fitting, new samples or claims of blind prediction.

## A consequence of the reflection model

Use exactly the [specified reflection family](../snow-angle/Plan.md#necessary-condition). Fix both zenith angles in (0°,90°). Measure relative azimuth φ from the projections of the two outward unit directions. Use the coordinate x = 1 − cos φ. Let u and v be the cosines of the illumination and viewing zeniths. Set

    B = sqrt((1−u²)(1−v²))
    z = 1 + uv + B − Bx
    d = (1−α²)(u+v)²/2.

For GGX width 0 < α ≤ 1, the distribution term is

    D = (α²/π) [1 + d/(z−d)]².

Indeed, the squared normal–half-vector cosine is (u+v)²/(2z). Thus z−d ≥ α²z > 0. The k-th derivative of 1/(z−d) is k! Bᵏ/(z−d)ᵏ⁺¹. Further, 1−sqrt(z/2) is nonnegative and has nonnegative derivatives of every positive order. Schlick's factor is a nonnegative constant plus a nonnegative multiple of its fifth power. Products preserve these derivative signs by the product rule. The specified masking and denominator are constant in x. Constant diffuse reflection and nonnegative sums preserve the signs too.

Consequently, every positive-order divided difference at distinct x values must be nonnegative. Interpolate any k+1 nodes with a degree-at-most-k polynomial. Its leading coefficient is the divided difference. Applying Rolle's theorem k times to the interpolation residual makes that coefficient equal to the k-th derivative of the response somewhere between the extreme nodes divided by k!. For the interpolation identities see [de Boor, Divided Differences](https://arxiv.org/abs/math/0502036). The argument uses established calculus. We make no priority claim.

In particular, a response can increase and be convex yet still fail. The synthetic curve (1+x²−x³/8)/10 is nonnegative, increasing and convex on [0,2], but its third divided difference is −1/80 on every four distinct nodes. A flat scalar law meeting all of these tests could still fail to represent the measurements. The same restrictions need not apply to tilted normals, a changing masking term, volume scattering or a changing footprint.

## Fixed comparisons

Use only the same 30 eligible sweeps, the same three files, masks, angles, positive entries and four wavelengths as the [original protocol](../snow-angle/Plan.md). The full [source attribution and changes](../snow-angle/Results.md#verification-and-provenance) apply. No other data or synthetic substitutions. Keep 18 incomplete sweeps excluded. Count samples separately. Preserve the 700 nm primary band and treat 900, 1300 and 1500 nm as separate infrared diagnostics. Retain 1%, 2% and 5% as sensitivity thresholds.

For each order k from 1 to 6 and every subset of k+1 of the seven azimuths, define weights wᵢ = 1 / ∏ⱼ≠ᵢ(xᵢ−xⱼ) within the subset. For positive measurements yᵢ, the exact fractional tolerance needed for **this one inequality** is

    max(0, −Σ wᵢyᵢ) / Σ |wᵢ|yᵢ.

Each measurement can move by at most the fraction times its own value. Moving each in the direction of its weight attains the upper endpoint of the divided difference. Take the maximum over subsets at each order and retain all positive maximizing witnesses in ascending azimuth order. This gives a lower bound on the tolerance needed to meet the constraints simultaneously. Never interpret it as a fit or jointly sufficient tolerance.

The primary question is whether any complete red sweep excludes the family at 5% under a higher-order inequality while passing the first-order check at the same 5% tolerance. Report strict exceedances at every threshold for each order, the combined maximum and the first order that crosses each threshold. Retain zero bounds, ties and all negative findings. No choice of order, wavelength or angle based on which gives the strongest result.

Use strict comparisons on unrounded values. A zero bound has no positive witnesses. If several orders attain the same positive maximum, identify all such orders. There are 120 subsets of size at least two per sweep. They share readings. They do not represent 120 independent observations.

## Validation

Compute with exact numbers of the form a + b√3 for rational a,b. Determine signs algebraically. Independently check divided differences by recursion using at least 60 decimal digits, with absolute tolerance 10⁻²⁰ on normalized bounds. For each positive maximizing subset check feasibility at its bound and failure immediately below using exact arithmetic. Reproduce every first-order fractional result and witness from the original comparison. Require agreement on all threshold outcomes. Stop interpretation on disagreement. Test constant, rising affine, the cubic above and an example that violates monotonicity. Verify direction conversion and analytic derivative signs using the original vector fixtures and an independent grid of direct evaluations before scoring.
