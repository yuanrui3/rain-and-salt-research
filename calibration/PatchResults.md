# A zero average can hide calibration error

Averaging the signed light differences over all four patches gave a perfect zero on every null repeat. Yet the individual patch means on one return visit were **+1, −3, +2 and 0** in the same units. The errors cancelled. The largest absolute patch mean was three.

The [design](PatchPlan.md) uses invented linear luminance readings in units U = 2⁻¹³. Each record covers two views, two anchors per view and three pixels per anchor. The original calibration fixture supplies the other five channels. Each of the two input streams has 216 samples. All key sets are specified before reduction.

## Which quantity is the control measuring?

The patch rule takes the mean signed difference within each registered patch, then the largest absolute result across patches and null repeats. The pixel rule uses the largest individual magnitude. The pooled rule takes the absolute mean over all patches for each repeat. The absolute rule averages magnitudes within each patch. Only the null reduction changes.

| Rule | Largest fit null | Bound | Largest verification null | Luminance status | Joint eligible |
|---|---:|---:|---:|---|---|
| patch | 3 | 4 | 3.75 | verified | yes |
| pixel | 9 | 10 | 11.25 | challenge too small, unstable null, unresolved response | no |
| pooled | 0 | 1 | 0 | verified | yes |
| absolute | 5 | 6 | 6.25 | unstable null, unresolved response | no |

All values use U. The bound adds one unit to the largest fit null. Each verification group uses challenges of size eight with weakest measured responses +6 and −6. Equality to the bound does not resolve a challenge. This matters for the absolute rule even before considering the failed verification null. The positive evaluation example has a light contrast of eight.

The patch and pooled rules passed the same example despite a fourfold difference in their bounds. Only the patch rule measures the intended worst repeat error in patch means. No rule was selected by its outcome. A [paired heater example](PatchSelection.md) shows how the two passing rules changed the number of eligible comparisons.

## Missing samples

The [reducer](patches.py) matches both streams by group, control, view, anchor and pixel. Deleting any one sample withheld the affected group’s light summary and prevented joint eligibility in all 432 cases. Replacing one pixel identifier by either sibling kept the row count fixed. All 864 such inputs were rejected. A nonfinite sample was still rejected when another sample was missing.

Run `python -B calibration/test_patches.py`. The [independent calculation](test_patches.py) subtracts rational patch means, checks the intermediate values and decisions and tests reordered streams. The simulation assumes correct registration, matched exposure and no clipping. These are checks on aggregation. They provide no measured tolerance or error frequency.
