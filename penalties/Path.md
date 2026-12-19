# The signal entering the shader was already less stable

Increasing the interaction weight made the predicted thickness contrast steadier across schedules. It also made the rime contrast slightly less steady. **The increase in drift was already present in the frost signal formed from these two quantities.** With all 164 pairs, it rose by 0.82% for continuous frost and by 21.58% after rounding. The learned corrections changed the size of the effect. The same direction appeared in the base roughness alone.

[Retrospective rules](Stages.md) · [All stage values](stages.txt) · [Pair sensitivity](Concentration.md) · [Material code](../materials/ice.py)

## Follow one contrast through the material

At each stage, subtract the dry-first value from the wet-first value separately for each schedule. Then subtract the early response from the late response. We compare the root mean square (RMS) of this signed drift under the higher and lower interaction weights. Each percentage uses the lower-weight RMS at the same stage as denominator. These percentages cannot be added across stages.

![Stage changes for continuous and eight-bit frost with and without the previously identified pair.](stages.svg)

The coverage mask is fixed across schedules within each history, but it can differ between histories. Applying it to continuous frost raised the relative increase from 0.82% to 2.94%. For rounded frost it reduced the relative increase from 21.58% to 17.11%. Closed sites remain in every reported average.

Pair 30 is the [previously identified](exclusions.txt) influential pair in the zero-based selected sequence. Excluding it from scoring changed the continuous input result to a 1.81% decrease. The corresponding roughness and normal drifts fell by 0.84% and 0.71%. With eight-bit frost all three still rose. This diagnostic leaves the fitted predictors and all 164 primary observations intact.

## Separate the contributions to roughness

Let g be the product of the chosen frost signal and reference coverage. Let c be the third network output after clipping to [−1.5, 1.5]. The base term is 0.09 + 0.42g and the learned term is 0.16gc. Together they range from 0.09 to 0.75, inside the final clamp. If B and L are the signed drifts in those terms, the full mean squared drift is

    mean((B + L)²) = mean(B²) + mean(L²) + 2 mean(BL).

The table subtracts the lower-weight mean square from the higher-weight one. Each entry is in units of 10⁻⁹ squared roughness. Values are rounded separately.

| Pairs | Frost | Base | Learned | Twice the product | Total |
|---|---|---:|---:|---:|---:|
| All 164 | Continuous | +5.879 | +0.382 | +0.740 | +7.001 |
| All 164 | Eight bits | +137.166 | +5.646 | +13.534 | +156.346 |
| Excluding 30 | Continuous | −2.117 | +0.082 | +0.391 | −1.644 |
| Excluding 30 | Eight bits | +138.007 | +5.681 | +13.617 | +157.305 |

On all pairs, the base term accounts for 83.97% of the increase for continuous frost and 87.73% after rounding. The learned and cross terms both add to it. Without pair 30, the base term decreases for continuous frost. Both other terms offset part of that decrease. Treating the two terms as independent would miss the cross term. These are accounting identities for this material, with no causal interpretation.

The normal uses the first two network outputs to form a vector whose third component is one. Normalization left the direction of the RMS change intact in all four cases. That comparison isolates the normalization step only. It does not remove the learned normal correction or measure what a player sees.

## Checks and scope

From the repository root run `python -B penalties/stages.py`, `python -B penalties/verify_stages.py` and `python -B penalties/stage_figure.py`. The [stage calculation](stages.py) reconstructs the network from its weights, checks the byte values and masks, verifies material outputs and inverts the unit normals. It reconciles final RMS values against the earlier pair energies, checks base scaling and requires squared drift closure within 10⁻¹⁴.

The [second calculation](verify_stages.py) uses ordinary base and neural evaluator calls, recovers the learned term by subtraction and checks 32 RMS rows and 12 mean-square rows. It rejects a missing row, duplicate row, arm swap, wrong direction and reversed cross term. The [plot](stage_figure.py) reads the checked RMS table. Both calculations share the original physical predictions, material coefficients and synthetic histories. They test numerical consistency only. The original comparison still fails its joint decision rule.
