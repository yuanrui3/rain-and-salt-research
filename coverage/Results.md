# Predicted ice coverage preserved both drift increases

**With predicted coverage, raising the interaction weight increased roughness drift by 16.34% and normal drift by 17.84% for the neural material.** Both changes also occurred with the analytic material. The direction survived removal of the reference coverage input in these 164 previously inspected synthetic storm pairs.

[Protocol fixed before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/97c0d20111eddafb56ce6c175a3b93b4857aad61/coverage/Plan.md) · [All scores](results.txt) · [Independent calculation](independent.py)

The [individual storm comparison](PairResults.md) found one strict reversal among 164 pairs. On the first pair in replay order, higher minus lower normal drift went from +7.22 to -16.60 millionths for the neural material and from +8.55 to -15.64 millionths for the analytic material. Predicted coverage favored the higher weight on that pair. No roughness comparison reversed. In each channel and material, five ties became decisive. The [protocol](PairPlan.md) counts these separately. Run `python coverage/pair_audit.py` to check the tables and margins with the independent shader.

In the [16 coverage substitutions](SwitchResults.md), both materials reversed exactly when the early update in the wet-first history used predicted coverage. A [check of the encoded inputs](test_switch_results.py) explains why only two distinct comparisons appear. Only the lower-weight fit changed a coverage code, from 127 to 128 in that cell. Its frost code stayed at 13. The higher-weight fit kept the reference coverage throughout. The ranking therefore changed because the lower-weight result moved. This is a retrospective explanation of one selected pair.

The first attempt under the [protocol](SwitchPlan.md) stopped on a [normal-channel indexing error](SwitchCheck.md) before any substitutions. We published the correction before restarting.

## What changed?

Earlier predictions used each history’s reference coverage under both schedules. Here each prediction supplies its own coverage, derived from its own ice thickness. We kept the same frost codes, weather histories and update schedules. The analytic reference stayed fixed. Drift measures how much moving an update changes the wet-first minus dry-first response at 16 registered sites. Each entry is RMS, with three normal components contributing one vector per site.

| Material | Coverage | Channel | Lower weight | Higher weight | Change | Direction |
|---|---|---|---:|---:|---:|---|
| Neural | Reference | Rough | 0.000660494 | 0.000769804 | +0.000109310 | increase |
| Neural | Reference | Normal | 0.000101932 | 0.000120338 | +0.000018405 | increase |
| Neural | Predicted | Rough | 0.000660964 | 0.000768995 | +0.000108031 | increase |
| Neural | Predicted | Normal | 0.000101993 | 0.000120187 | +0.000018194 | increase |
| Analytic | Reference | Rough | 0.000660506 | 0.000769785 | +0.000109280 | increase |
| Analytic | Reference | Normal | 0.000102098 | 0.000120456 | +0.000018358 | increase |
| Analytic | Predicted | Rough | 0.000660976 | 0.000768977 | +0.000108001 | increase |
| Analytic | Predicted | Normal | 0.000102154 | 0.000120300 | +0.000018145 | increase |

Changes use unrounded values. For the neural material with predicted coverage, higher weight lowered mean absolute roughness response error but raised normal response error and both endpoint errors. The uncorrected coarse solver retained zero material drift with nonzero response errors. The full report includes those controls.

## How often did the mask change?

The first four counts compare 656 cells to the reference. The final column compares early and late predictions for 328 individual histories. A code difference can disappear on a flat part of the coverage function. The coarse solver illustrates this.

| Arm | Unequal codes | Unequal masks | Positive on zero | Zero on positive | Schedule changes |
|---|---:|---:|---:|---:|---:|
| main | 125 | 113 | 4 | 0 | 27 |
| both | 123 | 111 | 3 | 0 | 32 |
| coarse | 3 | 0 | 0 | 0 | 0 |

Here main denotes lower weight and both denotes higher weight. A mask change need not alter shading, for example when frost is zero.

## Why did the increases shrink?

Let R denote the drift vector under reference coverage and G the change in that vector with predicted coverage. The change in its squared length is the squared length of G plus twice its dot product with R. The table gives **higher minus lower** differences in these averages, in units of 10⁻⁹. The mixed term accounted for more of the reduction on both channels and materials.

| Material | Channel | Squared change term | Mixed term | Total |
|---|---|---:|---:|---:|
| Neural | Rough | -0.3144 | -1.5513 | -1.8657 |
| Neural | Normal | -0.0095 | -0.0390 | -0.0485 |
| Analytic | Rough | -0.3142 | -1.5505 | -1.8648 |
| Analytic | Normal | -0.0097 | -0.0394 | -0.0491 |

The negative totals show that the drift increase narrowed. They do not imply a reversal. This comparison tests one coverage rule on a fixed simulation. It cannot establish a visual effect, validate coverage on real ice or attribute the increased drift solely to the network.

## Reproduction

Run `python -B coverage/test_mask_scores.py`, `python -B coverage/test_render.py`, `python -B coverage/measure.py` and `python -B coverage/test_tables.py` from the repository root. The [replay](measure.py) checks the original scores, then independently verifies the new scores before printing. Each score row contains RMS drift, mean response error and mean endpoint error. The terms rows contain the two squared-error contributions for one arm. Difference rows subtract the lower arm from the higher arm.
