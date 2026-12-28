# A directional coverage check for a prediction score

When a prediction under one lamp is precise, a fitted normal can still be [very uncertain sideways](Axial.md). Testing several lamps helps if their directions cover the space. We can quantify what a mean prediction variance guarantees.

Let Q contain m fixed unit query directions as rows. In the linear diffuse model let C be the covariance of a fitted scaled normal. Define

    H = QᵀQ / m,     λ = smallest eigenvalue of H,
    R = trace(Q C Qᵀ) / m = trace(H C).

Here R averages prediction variances of the mean signals, excluding any measurement noise in reserved targets. It does not include bias.

## Guarantee

For every unit direction u,

    λ uᵀCu ≤ λ trace(C) ≤ R.

The first inequality uses positive semidefiniteness of C. For the second, diagonalize H. Each diagonal term of C in that basis is nonnegative and receives weight at least λ. When λ is positive, R/λ bounds the sum of coordinate variances and hence every directional variance.

The coefficient λ is sharp for the trace bound over all positive semidefinite C. Put all variance along a unit minimum eigenvector v by taking C = vvᵀ. This also saturates the directional bound for u = v. A singular H misses this variance entirely. Scaling it arbitrarily defeats any uniform finite bound on all coordinates, since some component of v is nonzero. An individual coordinate may still be well covered. A rank-one covariance need not arise from a full-rank four-lamp fit.

## A weak guarantee can coexist with a good choice

We used the [same five lamps](Axial.md) and retained four to minimize R. Each panel includes the axial direction. The fixed panel adds (0.6,0,0.8) and (0,0.6,0.8). The closing panel instead adds (s,0,c) and (0.6s,0.8s,c), with s and c as in the construction.

| Panel | λ at t = 0.1 | λ at t = 0.0001 | Omission at all four settings | Lateral error factor at t = 0.0001 |
|---|---:|---:|---|---:|
| Axial only | 0 | 0 | E | 2657.23 |
| Fixed | 0.04808 | 0.04808 | C | 1 |
| Closing | 0.00523 | 0.00000000533 | C | 1 |

The factor compares lateral standard error with the smallest attainable among the five designs. Both three-direction panels selected the lateral optimum at every tested setting. The closing panel lost almost six orders of magnitude in λ without changing its choice. Its coverage gives a much weaker worst-case guarantee. Comparing raw mean variances across panels would also change the prediction targets.

[Plan](DirectionalPlan.md) · [Complete results](directional.txt) · [Test](test_directional.py). Run `python -B staf/test_directional.py`. Exact rational scores determine all winners. Independent rectangular least squares checks the variances for all 60 panel and omission combinations. This idealized calculation assumes fixed visibility, known gains and a linear response. It does not certify a nonlinear renderer or a neural normal estimate.

[A roughness ambiguity](RingGain.md) arises when all four synthetic lights share one unknown gain.
