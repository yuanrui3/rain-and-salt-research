# Accurate under one light, arbitrarily uncertain sideways

Choosing four lamps for the most precise prediction under a single target light can sacrifice an arbitrarily large factor in lateral precision, even when **every** candidate design has full rank. This is a constructed limit. The lamps become nearly coplanar in the design chosen for prediction.

## Construction

Fit a free scaled diffuse normal using four of five unit light directions. The true normal and the reserved prediction direction are both (0,0,1). Each linear observation has independent centered noise of variance one. Let 0 < t ≤ 1/10 and set

    s = 2t/(1+t²),    c = (1−t²)/(1+t²).
    A, B = (±5/13, 0, 12/13)
    C, D = (0, ±s, c)
    E    = (0, 4/5, 3/5).

All lights are front-lit. When A or B is dropped, C and D span the yz plane and the other of A and B supplies x. Otherwise A and B span the xz plane and at least one remaining row supplies y. Thus every four-row fit has rank three.

## Why the prediction selects the wrong panel for y

In a design matrix with columns x, y, z, the reciprocal variance of the fitted axial component is the squared length left after projecting z away from the span of x and y. This follows by eliminating the two nuisance coefficients in least squares. It is at most the squared length of z.

Dropping E attains that upper bound because the opposite lateral contributions cancel. It also uniquely maximizes the bound since 3/5 is strictly smaller than both 12/13 and c. Thus dropping E uniquely minimizes axial prediction variance. Its lateral variance is 1/(2s²), since y is orthogonal to both remaining columns.

A design retaining A, B and E can estimate z from (13/24)(A + B), where letters now denote measurements. Subtract 3/5 of this estimate from E and multiply by 5/4 to estimate y. This unbiased estimator has variance

    (25/16) [1 + 2(13/40)²] = 969/512.

Least squares using all four retained observations can only improve on that variance. Conversely, y information is at most four for any four unit directions, so the best lateral variance lies between 1/4 and 969/512. The lateral **standard error** ratio of the prediction choice to the best attainable choice is at least

    16 / (√969 s),

which diverges as t tends to zero. The divergence comes from the numerator. The best lateral precision stays bounded.

## Numerical checks

At t = 1/10 and 1/10000 the ratios are 2.88 and 2657.23. Across the [four checks](axial.txt), dropping C always minimized lateral variance and dropping E always minimized axial variance. The proof only needs a feasible alternative and makes no claim that C wins at every intermediate value.

The [plan](AxialPlan.md) and [test](test_axial.py) extend the [finite comparison](KeepFour.md). Run `python -B staf/test_axial.py`. Rational inverse Gram matrices agree with an independent QR calculation.

This concerns a single prediction direction. For example, testing predictions along three orthonormal axes would sum their variances to the trace of the covariance, which bounds each coordinate variance. The large values here describe a free linear fit. They cannot be read as angular errors of a unit vector or as performance on a measured surface.

[Directional coverage](Directional.md) bounds total uncertainty using several prediction directions.
