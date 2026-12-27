# More stable thickness, less stable shading

**Giving the interaction nine times its original weight reduced the effect of update timing on predicted ice thickness. Both roughness and shading normals became more sensitive to timing.** The correction failed the [predefined rule](Plan.md#endpoints-and-decision) against both weighting controls and the uncorrected coarse solver.

## What was measured

We reused 164 pairs of synthetic weather histories from the [preview study](../observations/README.md). Each history enters a 24–56 minute block of common weather at its own ten-second reference state. We run the same two physical steps in opposite order, placing the intermediate update either eight minutes after the start or eight minutes before the end. Each fitted arm adds a correction once at the end. The comparison tests whether an existing difference survives that block. The earlier recurrent fit is unchanged.

The response is wet-first minus dry-first. Drift measures how much that signed response changes between schedules, using root mean square (RMS) over pairs and sites. Error measures the distance from a shared reference, averaged equally over schedules. The normal metric uses Euclidean distance between vector differences. We held the neural material, 16 surface coordinates and branch-specific reference coverage fixed. The appearance target is analytic.

## Main comparison

The [loss decomposition](../scope/README.md) separates common bias, history error, schedule error and their interaction. The first three weights stay at 1, 5 and 5 for main and both. The interaction weight changes from 1 to 9. Scaled multiplies every main weight by 5/3 to match the total weight of both relative to the ridge penalty.

| Metric | Main | Both | Scaled | Coarse |
|---|---:|---:|---:|---:|
| Thickness response drift (mm) | 0.00127917 | 0.00117838 | 0.00130163 | 0.00041013 |
| Thickness response error (mm) | 0.00163026 | 0.00163155 | 0.00163189 | 0.00032035 |
| Thickness endpoint error (mm) | 0.00315846 | 0.00312417 | 0.00317018 | 0.00022553 |
| Roughness response drift | 0.00066049 | 0.00076980 | 0.00069781 | 0 |
| Normal response drift | 0.00010193 | 0.00012034 | 0.00010608 | 0 |
| Roughness response error | 0.00042919 | 0.00041382 | 0.00042453 | 0.00030610 |
| Normal response error | 0.00008774 | 0.00008824 | 0.00008776 | 0.00007616 |

The thickness response error for both increased slightly relative to main and fell slightly relative to scaled. Both comparisons kept their direction with a two-second reference. Compared with either control, both reduced roughness response error but increased normal response error. Rime, roughness and normal endpoint errors increased on each schedule. The [full report](weather.txt) lists all 11 failed conditions against main, 9 against scaled and 17 against coarse. These are overlapping checks on the same examples.

The frost byte changed between schedules on 67 of 328 branches for both and 57 for main. No such change occurred for coarse. Both branches had positive coverage in 84 pairs, one in 17 and neither in 63. All 120 near ties remained in the analysis. No method produced a large false ice case or a miss under the planned definitions.

## Other controls

| Objective or solver | Thickness response error (mm) | Thickness response drift (mm) |
|---|---:|---:|
| Endpoint only | 0.00156791 | 0.00149571 |
| Endpoint plus history | 0.00169669 | 0.00180161 |
| Endpoint plus schedule | 0.00147383 | 0.00100251 |
| Aligned 60-second replay | 0.00001288 | 0 |
| Continuous solution | 0.00000259 | 0 |

The uncorrected coarse solver had lower thickness response error than all six fits. The 60-second and continuous controls had lower errors still. The planned comparison offers no evidence for preferring the learned correction here. It cannot establish visibility in a rendered image, the effect of a player action or transfer to new storms.

## Did the compared runs receive matching inputs?

The [retrospective audit](Inputs.md) recorded the arguments and returned states at all 21 batched physical calls. Both schedules started from each branch's own prefix endpoint, handed the intermediate state to the second call and received the same weather for the same total duration. The measured feature ordering and physical control rows agreed with these calls.

The [checker](trace.py) independently reconstructed the reference cover gates and predicted frost codes. It verified all 5,904 method cells plus 328 reference branches at 16 sites each. Of 99,712 material samples, 43,472 had closed gates. These are repeated evaluations of 164 pairs. All ten deliberate faults were rejected, including a swap of the schedules that preserved the total duration. The original report reproduced within its release tolerance. Run `python -B penalties/trace.py` for the [results](trace.txt).

This verifies inputs at the inspected boundaries. It leaves errors in the shared equations possible. The [precision comparison](Precision.md) found that the increase in material drift persisted with continuous frost. Byte rounding amplified the absolute increase about tenfold.

The [pairwise audit](Concentration.md) found the pooled pattern in 12 of 164 pairs with eight-bit frost and 26 with continuous frost. A single pair determined the direction of both continuous material changes. All pairs remain in the scores.

The [stage analysis](Path.md) traces the change to the frost signal before neural evaluation. Even the base roughness term alone followed the full roughness direction in each comparison.

## Reproduce

The [site analysis](StormSites.md) compares fixed and changing selections of the same surface locations. Run `python -B penalties/test_storm_sites.py` for all site checks, including the [minimum number of changes](StormSwitch.md).

From the repository root run `python -B penalties/verify.py`, `python -B penalties/study.py` and `python -B penalties/audit.py`. The [objective checks](results.txt) preceded the weather comparison. The [two solvers](verify.py) implement the same [ridge objective](objective.py) using transformed rows and direct cell differences. A consistent relabeling preserves the fit. Swapping just the late labels in the constructed history example changes its cost from 20 to 4.

The [study](study.py) excluded whole pairs in four folds of 45, 42, 39 and 38, refitting feature statistics inside each training fold. All 24 fits passed the independent prediction checks before clipping. A separate scalar solver checked 20 physical endpoints. The [report audit](audit.py) checks the earlier physical controls, arithmetic and decision lists. The reused training examples remain exploratory.
