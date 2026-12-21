# Why a three-by-three matrix suffices for one site

The [protocol](LocalCapPlan.md) uses a lower bound and an explicit lamp. This note explains why the bound can match the true minimum in exact real arithmetic. It is a derivation of a low-dimensional semidefinite optimization fact. Numerical decisions still require the protocol's certificates. The argument makes no novelty claim.

## Lift the direction to a matrix

Fix a symmetric gap matrix Q. The response of a unit lamp l is lᵀQl. Put C = diag(−1, −1, 1). The high-lamp constraint is lᵀCl ≥ 0, with the sign of l chosen to put it above the surface. Replace llᵀ by any positive semidefinite matrix H with

    trace(H) = 1,      trace(CH) ≥ 0.

The objective becomes trace(QH). A rank-one H recovers a permitted lamp since its vertical component has magnitude at least 1/√2. Choosing the positive vertical sign leaves the quadratic unchanged. Illumination itself is computed only with that upward lamp.

## Reduce rank without changing the elevation constraint

Factor H = VVᵀ with V having r independent columns. For r ≥ 2 there are at least three independent entries in a symmetric r-by-r matrix D. Choose a nonzero D satisfying

    trace(VDVᵀ) = 0,      trace(CVDVᵀ) = 0.

These are only two linear equations. D has eigenvalues of both signs. Otherwise VDVᵀ would be nonzero semidefinite with zero trace. Along H(t) = V(I+tD)Vᵀ both trace constraints are unchanged. The interval on which I+tD is positive semidefinite has two finite endpoints of opposite signs. At each endpoint the rank drops. Since the objective is affine in t, at least one endpoint costs no more than H. Repeat until rank one.

In fact H is a convex combination of those two endpoints. Applying this recursively decomposes it into lamps at the **same elevation**, because the trace constraints fix H's vertical diagonal entry. This mixture represents a weighted average of squared responses. It does not model light summed before shading as in the [shared sky](Sky.md).

## Why the multiplier can be sharp

For −1 ≤ s ≤ 1 let f(s) be the minimum of trace(QH) with trace(H) = 1 and trace(CH) = s over positive semidefinite H. Each slice is nonempty by mixing horizontal and vertical projections. It is compact and the minimum exists. Mixing optimizers gives convexity of f.

Write m for the minimum over s ≥ 0. If m is the unrestricted minimum, λ = 0 works. Otherwise some negative s has f(s) below m. Convexity then forces f(0) = m. Take λ as the supremum of the slopes (m − f(s))/(−s) for s < 0. It is positive and finite because every such slope is bounded above by the slope from zero to one. Every right-hand slope is at least λ. Thus

    f(s) ≥ m + λs    throughout [−1, 1].

Applying this to every unit vector gives Q − λC − mI positive semidefinite. Conversely any checked multiplier gives a valid lower bound. Applying the same argument to −Q handles the maximum. In computation we may have a residual gap because the stored directions and multipliers are rational and the normal inputs have a finite representation.

## Why this matters across sites

The sum of the local minima is attainable when sites choose directions independently. With a common lamp, minimizing the sum can give a strictly larger value. Take two equally weighted sites with Q and −Q where Q = diag(1,0,0). Under a common light the average vanishes. With independent lights, one can achieve either −1/4 or +1/4 by putting one site overhead and the other at 45° toward x. The [synthetic test](test_local_verify.py) checks this cancellation with scaled contrasts and a storm omission.
