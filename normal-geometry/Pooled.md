# When can averaging hide a dependence on the lighting axis?

For a finite set of clamped-cosine response errors, averaging their **squares with positive weights** cannot hide dependence on the hemisphere axis when all normals lie above one tangent plane. Subtracting two such averages can. The distinction matters when comparing encoders because a constant difference can coexist with two strongly varying errors.

## What is already known

Taking hemisphere integrals is a classical transform. Its null space on square-integrable functions consists of even functions with zero integral. See [Gautier and Kitamura, Corollary A.1](https://arxiv.org/pdf/0907.2451#page=38) and [Rubin on hemispherical inversion](https://repository.lsu.edu/mathematics_pubs/1665/). Subtracting a function's spherical mean therefore makes its hemisphere averages vanish precisely when the original function is even. This immediately supplies a second route to the [single-list result](Horizon.md).

For a single list, the odd part of the squared response is half the product of a linear form and a cosine transform. If the linear form is nonzero, its complement of zeros is dense. Continuity then makes the cosine transform vanish everywhere. The underlying even measure must be zero by the injectivity of the cosine transform on even measures, discussed by [Molchanov and Nagel](https://arxiv.org/pdf/1806.08036#page=5). For finite lists the elementary argument below suffices. We claim no new inversion theorem.

## What to compute for a comparison

Let c number the centres and methods. Each has a signed list of unit normals in a common frame. Write w_cn for the total coefficient of direction n in list c. Missing directions have weight zero. For one shared lamp ℓ define

    R_c(ℓ) = Σₙ w_cn max(0, n·ℓ)
    d_c = Σₙ w_cn n
    H(ℓ) = Σ_c a_c R_c(ℓ)².

The scalars a_c can have either sign. For a difference between mean squared errors over N centres, use +1/N for the first method and −1/N for the other. Group normals by unoriented axis [n] = {n,−n}. Define

    b_[n] = Σ_c a_c (w_cn + w_c,−n) d_c.

**Criterion.** The hemisphere average of H is independent of its axis exactly when every b_[n] is zero.

Indeed, subtracting H(−ℓ) from H(ℓ) gives

    Σ_[n] (b_[n]·ℓ) |n·ℓ|.

If all the coefficients vanish then H is even. For necessity, the transform result implies that the displayed expression vanishes everywhere, using continuity. Fix one axis [n]. At a point v on its equator away from all other equators, let ℓ(t) = v cos t + n sin t. Every other term is smooth there. The selected term is

    [(b_[n]·v) cos t + (b_[n]·n) sin t] |sin t|.

Its first derivative has jump 2 b_[n]·v at zero, which must vanish. Varying v shows that b_[n] is parallel to n. Its second derivative then has jump 4 b_[n]·n, so the axial component must vanish too. Repeating over the finitely many axes proves the criterion. The same two components can be isolated by differentiating the [explicit horizon formula](Horizon.md) at h = n.

## Why positive weights matter

Assume all normals lie in a common open hemisphere. Orient each axis toward that hemisphere. There are no antipodal pairs, and

    Σₙ b_[n]·n = Σ_c a_c ‖d_c‖².

If every a_c is positive, zero coefficients force every d_c to vanish. Conversely those vanishing vectors make all the coefficients zero. This conclusion needs no independence between centres. In a comparison with signed weights, equality of the two weighted sums of squared vector lengths is necessary but may be insufficient. For example, compare two single unit normals along different upward directions. Their lengths agree, while their nonzero coefficient vectors sit on different axes.

## A constant gap between two varying errors

Let P be the response from the upward normal (0,0,1). Let Q use the four unit normals (±0.60, ±0.48, 0.64), with positive weights on one diagonal and negative weights on the other. Its vector sum is zero. Compare two equally weighted sites with lists P+Q and P−Q against two copies of P. At each lamp,

    [(P+Q)² + (P−Q)²]/2 − P² = Q².

The hemisphere mean of P² moves from 1/3 to zero when the axis flips from up to down. The difference between the methods stays at approximately 0.084560. This is an algebraic construction. It is not evidence for a particular compression stream.

The [tilted-axis calculation](TiltPlan.md) collects coefficients before evaluating a field. In a common open hemisphere its coefficients equal b_[n]/(3π). The criterion concerns constancy over **all** axes. It does not decide the sign over a restricted set. Run `python -B normal-geometry/test_pooled.py` for synthetic checks including opposite normals and signed comparisons.
