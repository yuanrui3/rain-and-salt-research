# When does turning the lighting hemisphere leave an error unchanged?

A filter averages a compressed normal map's shading error over neighbouring sites. One cheap geometric check averages the normal errors and takes the length. What has that check proved if the length is zero?

**For a shared diffuse lamp, a zero vector makes the mean squared error independent of the lighting hemisphere. The remaining error can be positive.** For a finite collection of normals strictly above a common tangent plane, this condition is also necessary. The result gives a way to separate cancellation from accuracy and to reuse a computation across different horizons.

## The signed field

Fix unit normals nᵢ in one frame and real weights wᵢ. For one site, take the two decoded normals after and before a mark, followed by the corresponding original normals. Give them weights (+1, −1, −1, +1). For a spatial average, concatenate these lists after scaling their weights by the filter coefficients. A bilinear average over four adjacent cells can involve nine sites and 36 weighted normals. Use one unit lamp ℓ for the entire list.

    R(ℓ) = Σᵢ wᵢ max(0, nᵢ·ℓ)
    d = Σᵢ wᵢ nᵢ
    Q(h) = mean of R(ℓ)² over the hemisphere h·ℓ ≥ 0.

Here h is a unit vector. The average uses uniform solid angle. Q measures sensitivity to a single direction chosen at random. Integrating radiance before squaring, using independent lamps at adjacent sites or moving the normals with the horizon would change the question.

## Separating geometry from the horizon

Let θᵢⱼ be the angle between normals i and j, βᵢ the angle from nᵢ to h, and ψ(t) = sin t − t cos t. Then

    Q(h) = ‖d‖²/3
         + Σᵢ<ⱼ wᵢ wⱼ ψ(θᵢⱼ)/(3π)
         + d · Σᵢ wᵢ [sin(βᵢ) h − βᵢ nᵢ]/(3π).

Only the last term changes with h. Evaluating all pair angles once costs quadratic work in the list length. Each new horizon then takes linear work. The three terms are signed contributions, so we retain roundoff in their sum. The identity does not imply that a renderer should evaluate them per pixel.

There is also a bound that requires no sampling of h. Let S be the full-sphere mean of R². By parity, 4S = ‖d‖²/3 + E[A²], where A is defined below. Applying Cauchy–Schwarz to the odd part gives

    |Q(h) − S| ≤ (‖d‖/√3) √(4S − ‖d‖²/3) / 2.

Thus a small vector residual compared with √S limits the fractional effect of turning the hemisphere. It does not bound S by itself.

**Derivation.** Put A(ℓ) = Σᵢ wᵢ |nᵢ·ℓ|. Then 2R(ℓ) = d·ℓ + A(ℓ). The hemisphere average equals a full-sphere average with density 1 + sign(h·ℓ) relative to uniform. Only the odd part (d·ℓ) A(ℓ)/2 of R² contributes to the signed term. The [full-sphere product](Hemisphere.md) for a pair is [π cos θ + ψ(θ)]/(6π). Summing gives ‖d‖²/6 plus the pair sum above.

For a unit normal n define J = E[ℓ |n·ℓ| sign(h·ℓ)] on the full sphere. With a standard three-dimensional Gaussian g, the corresponding Gaussian expectation is 3J by independence of radius and direction. Integrating by parts on the two sides of h·g = 0 gives

    3J = n E[sign(n·g) sign(h·g)]
       + 2h density(h·g = 0) E[|n·g| given h·g = 0]
       = n (1 − 2β/π) + 2h sin β/π.

The signs disagree on a fraction β/π of directions. The boundary term uses the density 1/√(2π) and the mean absolute value of a centred Gaussian with deviation sin β. The two half spaces contribute the jump of two. Substituting J into d · Σᵢ wᵢ Jᵢ/2 supplies the other ‖d‖²/6 and the stated horizon term.

## An exact converse for a finite list

Group coincident normals by adding their weights. For each unoriented axis {n, −n}, let c be the sum of the weights on its two directions, counting a missing direction as zero.

**Claim.** Q is constant over all unit h if and only if d = 0 or every c = 0.

If d = 0, R is even. If every c vanishes, A is zero and R is odd. Either way its square is even, so every hemisphere has the same average.

For necessity, suppose d ≠ 0 and choose an axis with c ≠ 0. Write F(n,h) = sin(β) h − β n. Since F(−n,h) = F(n,h) + π n, the varying contribution from this axis is proportional to c d·F(n,h). Follow a great circle h(t) = n cos t + v sin t with v a unit vector perpendicular to n. Near zero, β = |t| and

    d·F(n,h(t)) = (d·n) [sin |t| cos t − |t|]
                 + (d·v) sin |t| sin t.

Every other axis gives an analytic function of t near zero because the list is finite and its other angles avoid 0 and π. If d has a transverse component, choose v along it. The second term starts with (d·v) t|t| and its second derivative jumps. Otherwise the first term starts with −(2/3)(d·n)|t|³ and its third derivative jumps. Neither can be cancelled by analytic terms. Thus Q cannot be constant.

When all normals lie in a common open hemisphere, opposite pairs are impossible and vanishing c forces d = 0. In that setting Q can vanish for every h only if every grouped weight vanishes. Indeed a zero full-sphere average of R² forces R to vanish by continuity. Across the great circle perpendicular to any one normal, away from crossings with other circles, the jump in its directional derivative detects its grouped weight. This separates a zero vector from a zero relighting error.

## How large can the residual be near a flat surface?

Take four corners (±t, ±t, √(1−2t²)) with positive weights on one diagonal and negative weights on the other. Their signed vector sum is exactly zero. The two diagonal angles are 2 asin(√2 t) and the four edge angles are 2 asin(t). Therefore

    Q(h) = [2ψ(2 asin(√2 t)) − 4ψ(2 asin t)]/(3π)
         = 32(√2−1)t³/(9π) + O(t⁵).

The root mean square scales as t to the power 3/2 even though the vector proxy is identically zero. The [implementation](horizon.py) computes ψ near zero by a series to avoid subtracting nearly equal linear terms.

Run `python -B normal-geometry/test_horizon.py` on constructed fixtures. It compares the formula with the independent [spherical polygon calculation](hemisphere.py) for 60 signed fields, checks ten horizons on the original four-normal example and tests the small-angle law on 33 shrinking squares. A separate quadrature shades 36 constructed inputs together under three lighting hemispheres using 160 Gauss–Legendre heights and 1,024 azimuths, with absolute tolerance 10⁻⁵. These checks do not evaluate a fitted surface. The proof assumes a shared clamped cosine, with no shadows, spatially varying albedo or gloss. We make no priority claim for the integral or decomposition.
