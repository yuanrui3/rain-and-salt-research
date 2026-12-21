# Identical changes in normals can give different changes in diffuse light

Consider four unit normals in the same frame, two weather orders on each of two update schedules.

    u₁ = ( .60,  .48, .64)     u₂ = (−.60,  .48, .64)
    u₃ = ( .60, −.48, .64)     u₄ = (−.60, −.48, .64)

The vector changes u₁−u₂ and u₃−u₄ are identical. Use a white directional lamp with response max(0,u·ℓ). At ℓ = (.60,.80,0), the four responses are .744, .024, 0 and 0. The difference between the two changes is .72. By continuity it stays positive for a neighbourhood of directions above the horizon. If every normal faced the lamp, linearity would instead give zero.

How much does this effect matter across directions? A single lamp chosen uniformly on the upper hemisphere gives mean squared difference **0.084560** for this constructed example. The lamp is shared across the four cells. We square the response difference before averaging. This is a test of directional sensitivity. It does not simulate diffuse skylight or estimate human visibility.

## Integrating the square

For unit vectors u,v,h let K(u,v;h) be the average of max(0,u·ℓ) max(0,v·ℓ) over unit directions ℓ with h·ℓ ≥ 0. With signs s = (+1,−1,−1,+1), the desired mean square is

    Σᵢⱼ sᵢ sⱼ K(uᵢ,uⱼ;h).

The integral is a degree-two spherical polynomial clipped to a spherical polygon. [Belcour et al.](https://belcour.github.io/blog/research/publication/2018/02/01/sh-integral.html) treat the more general integration of clipped spherical harmonics. The derivation below specializes to at most three hemispheres and needs no polygon vertex ordering.

Let R be the intersection of the positive hemispheres with poles u,v,h. Drop duplicate poles. Opposite poles give area zero. Write A for the area. With three distinct poles it is 2π minus the sum of their three pair angles. To see this, each pair of signs disagrees on a fraction θ/π of the sphere by rotational symmetry. A mixed sign triple contains exactly two disagreements. The remaining all-positive and all-negative triples have equal areas. For two poles the area is 2π minus twice their angle. One pole gives 2π.

Let f(ℓ) = (u·ℓ)(v·ℓ). The spherical Laplacian of each linear factor is −2 times that factor. The tangential gradient of u·ℓ is u−(u·ℓ)ℓ. Thus

    Δf = 2(u·v) − 6f.

On the boundary with pole p, the outward unit conormal is −p. Integrate the Laplacian over R using the divergence theorem. Write Bₚ for the vector integral of ℓ along this boundary. The result after division by the hemisphere area is

    K = [2A(u·v) + Σₚ {(u·p)(v·Bₚ) + (v·p)(u·Bₚ)}] / (12π).

On p's great circle the other two hemispheres restrict the arc to the overlap of two semicircles. Their centres a,b are the normalized projections of the other poles onto the plane perpendicular to p. Integrating the unit circle on the overlap gives Bₚ = a+b. Indeed for separation θ the arc has angular width π−θ and its integral has magnitude 2 cos(θ/2) along the bisector. Opposing centres give zero. With one other pole the boundary is a semicircle and Bₚ = 2a. With no other poles it is a complete circle and Bₚ = 0.

An equivalent implementation groups the contributions by unordered pairs of distinct poles p,q. Set e₊ and e₋ to the normalized sum and difference of the poles. Each pair contributes

    2 sin θ [(u·e₊)(v·e₊) − (u·e₋)(v·e₋)]

to the boundary sum, doubled for the two-pole case. Substitute p = cos(θ/2)e₊ + sin(θ/2)e₋ and q = cos(θ/2)e₊ − sin(θ/2)e₋ into the projections to get this form. In particular the pair contribution tends to zero for coalescing poles even when the difference direction has no limit.

## Checks and limits

Averaging the results for h and −h must recover the full-sphere mean

    [sin θ + (π−θ) cos θ] / (6π),

where θ separates u and v. This is the first-order [arc-cosine kernel of Cho and Saul](https://proceedings.neurips.cc/paper/2009/file/5751ec3e9a4feab575962e78e006250d-Paper.pdf#page=2) divided by six for the present normalization.

Run `python normal-geometry/test_hemisphere.py` to check [the formula](hemisphere.py) against 160 independently integrated products and ten four-cell mean squares on invented inputs. Direct integration uses 144 Gauss–Legendre heights and 1,536 azimuths, with absolute tolerances 2 × 10⁻⁶ for products and 5 × 10⁻⁶ for mean squares. These checks do not certify very small differences from fitted normals. The example code rejects nearly parallel distinct constraints and exposes cancellation instead of flooring negative roundoff. No material fits, actual weather or rendered scenes enter this calculation.
