# Could a different blend of the two schedules do better?

**Thickness remained less accurate than the uncorrected solver in every fit, even when an oracle could choose the mixture separately for each storm pair.** Shading behaved differently. Allowing the oracle to make a separate choice at each site often brought the material score below the coarse solver’s error. Once in the 128 additional fits, a single coefficient even worked for both material channels across all storms and sites.

We already knew that the [equal mixture](Movement.md) left a gap. Here the oracle knows the reference and can move anywhere along the segment connecting the early and late predictions of the wet-first minus dry-first contrast. The comparison uses the same 164 synthetic pairs and 16 registered sites. The coarse score remains the mean of its two original schedule errors. We do not optimize the coarse solver.

## How much freedom does the oracle need?

Each row covers 16 feature draws crossed with four training partitions. The common oracle uses one coefficient per fit and channel. The local oracle can choose separately for each storm pair and, for materials, each site. Both must use the same coefficient for all three components of a normal contrast.

| Weight | Channel | Common and local beat coarse | Only local beats coarse | Neither beats coarse |
|---|---|---:|---:|---:|
| Lower | Thickness | 0 | 0 | 64 |
| Higher | Thickness | 0 | 0 | 64 |
| Lower | Roughness | 1 | 50 | 13 |
| Higher | Roughness | 0 | 51 | 13 |
| Lower | Normal | 1 | 58 | 5 |
| Higher | Normal | 0 | 62 | 2 |

No ranking tied within 10⁻⁹. In the original draw and partition, excluded from the table, both weights required local choices to beat the coarse solver for either material channel. Even local choices failed for thickness.

## The one common exception

The two wins in the first numeric column came from the same lower-weight fit, draw 18027 with the original partition. We then [checked whether the channels could share one coefficient](SharedBlendPlan.md). Of the 130 fits including original controls, the other 129 already failed in at least one channel when allowed separate coefficients.

For this fit a blend with about 93.17% of the late contrast gave roughness error 0.000305743 and normal error 0.000075276. The corresponding coarse scores were 0.000306104 and 0.000076157. On a grid spaced by 0.001, all 61 weights from 0.902 through 0.962 passed. Independent interval checks located the limiting roughness boundaries near 0.901176 and 0.962209. This is a retrospective existence check. At that weight the [two individual predictions](BlendEndpoint.md) both had larger errors than coarse in each channel. Selecting a coefficient with access to the answer provides no forecasting rule.

## Computing the bounds

Let x and y be early and late contrast errors relative to the same reference. For the local oracle, project zero onto the line segment from x to y. For the common oracle, minimize the mean norm of (1−a)x + ay over 0 ≤ a ≤ 1 by bracketing the slope. For any collection of vectors u with norm at most one, one per scored example, a lower bound on this minimum is

    min(mean u·x, mean u·y).

Each norm bounds its corresponding inner product, and the mean inner product varies linearly in a. At a kink we can combine supporting vectors from the two sides to balance their slopes. The calculated lower and upper values agreed within 10⁻¹¹ and gave the same ranking. These are numerical checks in floating point.

The [plan](BlendPlan.md) covers blends of output contrasts. A different simulation step, nonlinear material conversion or renormalization of normals can move outside these segments. The result does not rule those out. Run `python -B blend_score.py`, `python -B shared_blend.py` and `python -B test_blend.py` to reproduce and check the [separate](blend.txt) and [shared](shared-blend.txt) results.
