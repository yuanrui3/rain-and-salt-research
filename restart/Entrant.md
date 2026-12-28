# Why a normal can change while the film contrast stays fixed

The 19 newly eligible sites in the [restart comparison](FixedRestart.md) lost the same amount of film in each branch. At ten seconds the two film values were 1/8 and 5/8. At twelve seconds they were 0 and 1/2. The contrast stayed at 1/2. Did the fitted material invent the increases in normal discrepancy?

**All eleven increases also occur at the same sites under the analytic generator.** The remaining eight decrease under both. The [fitted table](../lookup/README.md) has the same signs. Freezing the network's internal film feature at 1/2 while keeping the true outer film multiplier makes the discrepancy increase at all 19 sites.

At each site let D be Euclidean distance between the omission and stamp unit normals. The faulty branch loses the stamp, making D the magnitude of its missing normal response. For each approximation we also compare individual normals to the analytic normals before subtraction and compare the signed change D(12) − D(10) with the analytic change.

| Material | Mean D at 10 s | Mean D at 12 s | Increases / decreases | Mean endpoint distance to analytic | Mean absolute error of change |
|---|---:|---:|---:|---:|---:|
| Analytic | 0.029133 | 0.029654 | 11 / 8 | 0 | 0 |
| Network | 0.029318 | 0.029672 | 11 / 8 | 0.000479 | 0.000375 |
| Frozen network | 0.029654 | 0.029672 | 19 / 0 | 0.001371 | 0.004228 |
| Table | 0.029781 | 0.030181 | 11 / 8 | 0.000405 | 0.000276 |

All three film-dependent materials show smaller roughness contrasts at all 19 sites. Mean absolute contrasts go from 0.224881 to 0.214493 for the analytic target, 0.224753 to 0.214392 for the network and 0.224873 to 0.214489 for the table. The frozen version stays at 0.214392. Endpoint distances average all four inputs including the common bare state. The last two columns measure different errors. The table has smaller errors on these two, yet the network's mean D at 12 seconds is closer to the analytic mean. Averaging first can conceal signed cancellation.

## What unit normalization alone does

For a fixed tangent slope vector of length k before multiplying by film f, normal tilt is arctan(kf). This tilt increases more slowly as f rises. Thus shifting a fixed-width film interval toward zero increases the angle between the normals for any k > 0. The chord also increases, since it equals twice the sine of half this angle. When k = 0 the chord stays zero. The raw slope contrast stays fixed. The roughness increment is affine, with slope between 0.18 and 0.66, so its change also vanishes. The frozen version shows this geometry at all 19 sites. For each of the three film-dependent materials the raw tangent and normalized contrasts agree in direction at every site.

## A sign threshold for this analytic material

Write H for 3.2 times the weighted cosine sum in the generator. Before component clipping the tangent vector is a fixed vector of length k (including the 0.14 scale) times

    g(f) = f [0.65 + 0.73 sech²(H + 1.8 f − 0.9)].

On 0 ≤ f ≤ 5/8 this is increasing. The negative term in its derivative has magnitude at most 2(0.73)(1.8)(5/8) times the maximum of |z|(1−z²) for |z| ≤ 1. That maximum is 2/(3√3), so the loss is less than 0.65. The 19 sites have k above 0.0202 and the largest unscaled correction component is bounded by 1.083, below the clip at 1.5. These site bounds use floating arithmetic.

Let a = g(1/8), b = g(5/8), c = g(1/2). For k > 0 the raw sign is the sign of c − b + a. Set q = exp(2H), t = exp(0.45), u(z) = z/(1+z)². Up to a positive factor this difference is

    4u(q) − 5u(qt) + u(q/t³).

Divide by q and clear the positive denominators. The resulting polynomial has signs −, −, +, +, + in ascending powers. There is one positive root by Descartes' rule and opposite signs at zero and infinity. Rational interval arithmetic bounds t by the exponential series through degree 22 plus a tail of at most twice the next term. The coefficient signs are strict throughout those bounds. Bisection brackets the root between 147473944581 / 2³⁷ and 147473944582 / 2³⁷. Thus the raw contrast increases above H ≈ 0.035235835 and decreases below it. The closest observed q is over 0.62 from the threshold.

For unit normals use tangent subtraction. The earlier span has tangent k(b−a)/(1+k²ab), while the later span has tangent kc. Both spans are in [0, π/2). The sign is now the sign of

    c − b + a + k²abc.

Normalization can reverse a small decrease, but cannot reverse an increase in this collinear model. For an abstract slope of length k = 0.1 with q equal to the lower bracket minus 0.0001, the raw expression is below −0.000012 and the corrected expression exceeds 0.00081. That example treats k and H as free parameters. It does not assert a realizable phase in this wave field. No observed site flips.

## Scope and checks

This retrospective diagnostic uses only the previously observed 19 sites at phase 100 and the original synthetic formula. It measures no performance in the field, game renderer, camera or human observer. A one-dimensional threshold need not describe the learned corrections, which can rotate their tangent directions. The threshold is conditional on these film pairs, nonzero k and inactive clipping.

The [wave-field bounds](UnitRidge.md) give a range in which the normal distance must increase or decrease for every nonflat site. They also exclude a second mathematical reversal at very low wave height.

## Reproduction

We selected the sites by the change in film support, before comparing the other materials. The eleven increases and eight decreases under the network were already known. The sign threshold is a subsequent explanation. We inspected the numerical coefficient signs before bounding them by interval arithmetic.

From the repository root, run each command with assertions enabled and NumPy installed.

    python -B restart/entrant.py
    python -B restart/check_entrant_note.py
    python -B restart/ridge_threshold.py
    python -B restart/check_ridge_threshold.py

The first calculation compares the [material implementation](../materials/ice.py) with a separate scalar expression at all 76 endpoints. It checks the table against dense interpolation and verifies the frozen angular distances. The sign tolerance is 1e−12. The threshold calculation bounds the coefficients by rational arithmetic and checks the sites numerically. The separate check evaluates the original gate at 65-digit precision and compares normalized dot products in the constructed example.
