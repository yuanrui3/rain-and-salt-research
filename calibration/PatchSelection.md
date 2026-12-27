# Pooling narrowed the advantage without reversing it

The [patch calibration](PatchResults.md) and its pooled alternative both accepted the [original heater example](../intervention/README.md). They admitted different subsets of a constructed range of light changes. Both favoured a fixed response with the true direction supplied over predicting no light response. The margin fell from 5.5U to about 3.14U when we pooled the calibration patches.

## What changed?

Keep the physical and material response of the original shared point fixed. Set the light difference between the action and its omission to −jU for integers j from −8 to 8, with U = 2⁻¹³ in linear luminance. The original difference of −0.125 was much larger and stays outside this grid. Each copy uses the same underlying example. Only the reference light value under the action varies.

The table gives mean absolute error in the signed light change in units of U. The fixed control always has magnitude six except at zero, where it predicts zero. It receives the reference direction, so it cannot be interpreted as a learned predictor. Each included copy receives equal weight.

| Selection | Copies | Exact | No response | Fixed | Lower error |
|---|---:|---:|---:|---:|---|
| patch | 8 | 0 | 13/2 | 1 | fixed |
| pixel | 0 | — | — | — | — |
| pooled | 14 | 0 | 5 | 13/7 | fixed |
| absolute | 0 | — | — | — | — |
| common | 8 | 0 | 13/2 | 1 | fixed |
| unfiltered | 17 | 0 | 72/17 | 36/17 | fixed |

The patch rule admits both signs at magnitudes 5 through 8. The pooled rule admits both signs at 2 through 8. A magnitude equal to either bound is excluded. The pixel and absolute rules failed luminance verification and admitted nothing, including in the original example. Missing scores remain unavailable. Thickness, roughness and normal errors were zero throughout the scored comparisons.

## Why did the margin shrink?

For magnitudes 1 through 8 the error of no response minus the fixed error is −4, −2, 0, 2, 4, 6, 6 and 6. At zero the two controls tie. Pooling adds both signs at magnitudes 2, 3 and 4. The added differences sum to zero. Dividing the same total of 44 by 14 instead of 8 accounts for the entire change. On the common eight copies both rules give identical scores. For other response magnitudes the same selection change can [reverse the ranking](SelectionBoundary.md).

Run `python -B calibration/test_patch_selection.py`. The [replay](patch_selection.py) freezes the reference decision before scoring either control. The [test](test_patch_selection.py) constructs the expected index sets and errors directly. The [design](PatchSelectionPlan.md) estimates no frequency of these contrasts in real interventions and gives no reason to substitute a pooled calibration.
