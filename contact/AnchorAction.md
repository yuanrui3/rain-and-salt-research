# Equal calibration readings can hide a different action effect

In the [phase sweep](AnchorForward.md), three site pairs remained ambiguous after measuring all 17 calibration levels. Each admitted exactly one pair of different current levels under the allowed one-code errors. For each case, starting at any admissible depth, subtract 16 units with clipping and then add the desired level. These histories produce the two candidate states. The decoder knows the neighborhood, phase and material. It sees neither the true site nor any post-action reading.

| Material | Phase | Center | Sites in order | Current levels | Common target code |
|---|---:|---:|---|---|---:|
| Neural | 251 | 160 | 159, 161 | 9, 8 | 63 |
| Analytic | 142 | 68 | 68, 81 | 5, 6 | 49 |
| Analytic | 251 | 191 | 190, 192 | 8, 7 | 58 |

**Correction to the initial check.** We initially assumed that the analytic failure at phase 251 involved the same sites as the neural failure. That assertion failed. The earlier report listed per-phase counts and only the first failed example per material. Direct enumeration identified sites 190 and 192 for the analytic case. We corrected the expected indices and checked the complete set by a second search. All numerical rows emitted before the failed assertion matched the rerun.

## What one prediction can achieve

For a fixed action, subtract the no-action outcome at the same site. Call the two possible effects a and b. The same transcript forces one prediction c. The triangle inequality gives max(‖c−a‖, ‖c−b‖) ≥ ‖a−b‖/2. The midpoint attains equality for unrestricted predictions. The following radii concern just these two alternatives per case. A normal effect is a difference of unit vectors, without renormalization.

| Neural action | Level radius in 1/16 mm units | Roughness radius | Normal radius |
|---|---:|---:|---:|
| Add eight, cap at 16 | 0.5 | 0.007656 | 0.030590 |
| Floor halve | 0.5 | 0.007351 | 0.013676 |
| Subtract four, clip at zero | 0 | 0.001625 | 0.011527 |
| Clear | 0.5 | 0.005529 | 0.023166 |

Subtracting four changes every candidate level by the same amount. Even so, the continuous material effects differ in both channels for every pair. In the two analytic cases, addition and halving also have zero level radius. Clearing makes the final level identical, yet the change depends on the starting level. All twelve action comparisons have positive roughness and normal radii.

The [protocol](AnchorActionPlan.md), [calculation](anchor_action.py), [independent audit](test_anchor_action.py) and [complete results](anchor-action-v2.txt) include the transcripts, signed scalar differences and ranges. The result is conditional on bounded independent reading errors and uncertain registration. It gives neither an expected prediction error nor a visibility threshold.
