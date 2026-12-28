# Averaging encoded coordinates changes the answer

[Plan](DriftOrderFilterPlan.md) · [All assignments](drift-order-filter.txt) · [Filter](drift_order_filter.py) · [Independent calculation](drift_order_filter_oracle.py) · [Tests](test_drift_order_filter.py)

A [nonlinear grid](DriftOrderPower.md) preserved small changes at individual sites. Its encoded coordinates can give a different signal when averaged. With 16 bits per coordinate on 2 × 2 blocks, decoding before averaging kept all 32 reassigned rankings. Averaging the codes first changed three. The maximum vector error rose from 1.303 × 10⁻⁶ to 1.088 × 10⁻². Even removing integer rounding from the second approach left three changes.

For example, consider equal areas with x components 0 and 1/8. The signed square-root coordinates are 0 and 1. Their mean decodes to 1/32. Averaging the original x components gives 1/16 before normalization. Extra precision alone cannot make these operations commute.

## What we averaged

We split the 4 × 4 registered sites into aligned squares. The target averages the original directions in each square and normalizes the result separately for each weather history and update schedule. This spatial averaging alone changed the original normal drift ranking in one of the 32 reassignments at side 2 and seven at side 4. The table compares each method against its **own block size’s filtered target**.

The sites path decodes directions before applying the target averaging rule. The codes path averages signed integers before decoding the pair and reconstructing z. The ideal control averages the corresponding coordinates without integer quantization or binary32 arithmetic. Zero in the bits column marks this control. Bits are per coordinate.

Changes counts different rankings on reassignments 1–32. Lost counts previously nonzero pair drifts that fell to at most 10⁻¹² RMS, pooling both arms. Vector gives maximum direction error in Euclidean distance and RMS gives maximum absolute error in a pair’s RMS drift. The original assignment (0) kept its ranking for every path. No zero became nonzero.

| Side | Grid | Bits | Path | Changes | Lost 0 | Lost 1–32 | Vector 1–32 | RMS 1–32 | Vector 0 | RMS 0 |
| ---: | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | linear | 0 | ideal | 0 | 0 | 0 | 1.798e-05 | 2.069e-07 | 1.814e-05 | 1.446e-07 |
| 2 | linear | 12 | codes | 5 | 0 | 30 | 4.130e-05 | 4.355e-05 | 3.309e-05 | 2.821e-05 |
| 2 | linear | 12 | sites | 5 | 0 | 30 | 3.041e-05 | 4.356e-05 | 2.897e-05 | 2.822e-05 |
| 2 | linear | 16 | codes | 1 | 0 | 30 | 1.773e-05 | 1.813e-06 | 1.781e-05 | 1.280e-06 |
| 2 | linear | 16 | sites | 1 | 0 | 30 | 1.792e-06 | 1.773e-06 | 1.737e-06 | 1.296e-06 |
| 2 | power | 0 | ideal | 3 | 0 | 0 | 1.088e-02 | 1.079e-04 | 1.091e-02 | 7.226e-05 |
| 2 | power | 12 | codes | 3 | 0 | 0 | 1.088e-02 | 1.082e-04 | 1.091e-02 | 6.932e-05 |
| 2 | power | 12 | sites | 3 | 0 | 0 | 2.729e-05 | 3.349e-05 | 2.729e-05 | 2.676e-05 |
| 2 | power | 16 | codes | 3 | 0 | 0 | 1.088e-02 | 1.081e-04 | 1.091e-02 | 7.215e-05 |
| 2 | power | 16 | sites | 0 | 0 | 0 | 1.303e-06 | 1.108e-06 | 1.303e-06 | 5.587e-07 |
| 4 | linear | 0 | ideal | 0 | 0 | 0 | 1.771e-06 | 4.604e-08 | 1.807e-06 | 1.791e-08 |
| 4 | linear | 12 | codes | 9 | 1 | 105 | 1.534e-05 | 2.586e-05 | 1.353e-05 | 1.748e-05 |
| 4 | linear | 12 | sites | 9 | 0 | 45 | 1.534e-05 | 2.587e-05 | 1.348e-05 | 1.748e-05 |
| 4 | linear | 16 | codes | 1 | 0 | 30 | 1.863e-06 | 1.491e-06 | 1.767e-06 | 1.487e-06 |
| 4 | linear | 16 | sites | 1 | 0 | 30 | 9.236e-07 | 1.497e-06 | 9.236e-07 | 1.486e-06 |
| 4 | power | 0 | ideal | 3 | 0 | 0 | 1.354e-03 | 3.197e-05 | 1.372e-03 | 1.485e-05 |
| 4 | power | 12 | codes | 3 | 0 | 11 | 1.355e-03 | 3.198e-05 | 1.372e-03 | 1.459e-05 |
| 4 | power | 12 | sites | 9 | 0 | 11 | 9.401e-06 | 2.036e-05 | 9.401e-06 | 1.306e-05 |
| 4 | power | 16 | codes | 3 | 0 | 0 | 1.354e-03 | 3.192e-05 | 1.372e-03 | 1.481e-05 |
| 4 | power | 16 | sites | 1 | 0 | 0 | 6.499e-07 | 1.084e-06 | 6.374e-07 | 8.049e-07 |

For both widths and both sizes, averaging power codes lost fewer occurrences than averaging linear codes but had larger maximum vector error. These arithmetic tests do not estimate pixel radiance, device interpolation accuracy or apparent detail.

[What changes if each level stores its own normals?](DriftOrderLevel.md)

[How large can the scalar error be?](DriftOrderBias.md)
