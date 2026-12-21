# A lamp reversal that does not require grazing incidence

Two invented predictors have identical normals in the last two cells, so that schedule contributes zero to the contrast. In the first two cells let the normals be

* A, (±3/5, 0, 4/5)
* B, (0, ±20/101, 99/101)

For each pair the positive sign comes first. All four directions face every lamp within 45 degrees of vertical. The identical last two normals can be vertical.

**Across the upper hemisphere, B has less drift.** By the [illuminated cap bound](LampBounds.md), A has mean squared response at least

    (6/5)² (1−3/5)² (2+3/5) / 6 = 0.09984.

Clamping is 1-Lipschitz, so the response difference for B is at most the magnitude of the unclamped difference. Its mean square is at most (40/101)²/3, below 0.053.

**At a high lamp, either predictor can win.** For a lamp along (x,y,1) with x²+y² ≤ 1, subtract A's squared drift from B's. The gap is

    [(40y/101)² − (6x/5)²] / (1+x²+y²).

For (x,y) = (0,1/2) it is strictly positive. At (1/2,0) it is strictly negative. Both directions lie strictly inside the cap. In fact any nonzero tilt toward the y axis reverses the hemisphere ranking. Exactly vertical gives a tie. An average over directions can hide a reversal even where no dot product reaches zero.

This construction is separate from the [fitted protocol](FixedLampPlan.md). Run `python normal-geometry/test_fixed_matrix.py` for checks with exact fractions and normalized inputs.
