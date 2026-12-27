# The same two controls can exchange places when calibration changes

At a response magnitude of 11U, the fixed response beats no response by 2U with patch calibration. Pooling the calibration samples makes it lose by 1U. **Only the evaluation set changes.** Both controls receive the same constructed inputs as in the [6U example](PatchSelection.md). The fixed response receives the correct direction and returns zero at zero contrast.

## All response magnitudes

Write m for the nonnegative magnitude in units U = 2⁻¹³. On a selected copy with nonzero contrast magnitude x in these units the fixed response incurs absolute error |x − m|. No response incurs x. At zero contrast both errors vanish. The table reports the mean difference, fixed minus no response, in units U. A negative value favors the fixed response.

| Selection | Copies | Nonzero magnitudes | Positive tie | Difference at 6 | Difference at 11 |
|---|---:|---|---:|---:|---:|
| Patch | 8 | 5 through 8 | 13 | −11/2 | −2 |
| Pooled | 14 | 2 through 8 | 10 | −22/7 | 1 |
| Intersection | 8 | 5 through 8 | 13 | −11/2 | −2 |
| All | 17 | 1 through 8 | 9 | −36/17 | 32/17 |

Each magnitude occurs twice, once in each direction. The all-copy mean also includes the zero copy. Pixel and mean absolute calibration leave no eligible score.

For m ≥ 8 each nonzero copy contributes m − 2x. The positive tie is therefore twice the mean of the nonzero magnitudes in each row. All four tie points exceed eight. At eight the difference is negative and at zero it vanishes. Convexity places the difference strictly below zero between those two points. Beyond eight it increases linearly. Thus patch and pooled give strictly opposite rankings exactly when 10 < m < 13. At either endpoint one selection gives a tie. Restricting both to their common copies eliminates the difference for every m.

This [post hoc calculation](SelectionBoundaryPlan.md) illustrates selection sensitivity on copies of one synthetic heater example. The intended calibration remains the patch rule. The comparison gives no frequency of reversals and uses no measured scene. The [piecewise calculation](selection_boundary.py) finds roots from linear segments. Run `python -B calibration/test_selection_boundary.py` to compare signed rational errors and verify the paired scoring code at all integer magnitudes from 0 through 16.
