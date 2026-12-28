# Storing an already filtered normal

[Plan](DriftOrderLevelPlan.md) · [All assignments](drift-order-level.txt) · [Construction](drift_order_level.py) · [Scalar checks](test_drift_order_level.py)

For the nonlinear grid, both ways of storing a filtered normal reduced both maximum errors on reassignments 1–32 compared with [averaging stored codes](DriftOrderFilter.md). Yet the 12-bit direct method on a 4 × 4 block reversed the ranking on the original assignment. Even the 16-bit direct method on 2 × 2 blocks changed one reassigned ranking.

Direct computes each block direction from uncompressed sites and then encodes it. Rebuilt decodes the base sites first, averages and normalizes them, then encodes the result again. Both construct each level from the base tile. Each query reads one stored pair at the chosen block center. Four 2 × 2 blocks and one 4 × 4 block add five pairs to the original sixteen, an extra 31.25% in logical bits. This adds 120 bits at 12 bits per coordinate or 160 at 16, ignoring alignment and metadata.

## Results by block size

The headings use the [same definitions](DriftOrderFilter.md). Changes counts reassignments 1–32 only. The original assignment changed direction only in the case above. No zero became nonzero.

| Side | Grid | Bits | Path | Changes | Lost 0 | Lost 1–32 | Vector 1–32 | RMS 1–32 | Vector 0 | RMS 0 |
| ---: | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | linear | 12 | direct | 3 | 6 | 213 | 4.234e-05 | 6.785e-05 | 4.234e-05 | 5.734e-05 |
| 2 | linear | 12 | rebuilt | 4 | 1 | 102 | 6.087e-05 | 8.642e-05 | 6.087e-05 | 5.879e-05 |
| 2 | linear | 16 | direct | 0 | 0 | 30 | 2.692e-06 | 3.863e-06 | 2.692e-06 | 3.863e-06 |
| 2 | linear | 16 | rebuilt | 0 | 0 | 30 | 4.086e-06 | 4.393e-06 | 3.732e-06 | 2.962e-06 |
| 2 | power | 12 | direct | 0 | 0 | 11 | 1.904e-05 | 2.126e-05 | 1.904e-05 | 1.371e-05 |
| 2 | power | 12 | rebuilt | 3 | 0 | 11 | 3.288e-05 | 3.697e-05 | 3.288e-05 | 3.044e-05 |
| 2 | power | 16 | direct | 1 | 0 | 0 | 1.137e-06 | 1.621e-06 | 1.137e-06 | 1.110e-06 |
| 2 | power | 16 | rebuilt | 0 | 0 | 0 | 1.973e-06 | 1.829e-06 | 1.586e-06 | 9.491e-07 |
| 4 | linear | 12 | direct | 20 | 56 | 1861 | 4.189e-05 | 8.530e-05 | 4.028e-05 | 8.130e-05 |
| 4 | linear | 12 | rebuilt | 17 | 53 | 1825 | 4.539e-05 | 9.992e-05 | 4.539e-05 | 8.600e-05 |
| 4 | linear | 16 | direct | 3 | 10 | 263 | 2.560e-06 | 6.886e-06 | 2.560e-06 | 3.775e-06 |
| 4 | linear | 16 | rebuilt | 6 | 6 | 249 | 3.340e-06 | 5.876e-06 | 3.340e-06 | 4.776e-06 |
| 4 | power | 12 | direct | 4 | 4 | 119 | 7.096e-06 | 1.529e-05 | 7.257e-06 | 1.435e-05 |
| 4 | power | 12 | rebuilt | 5 | 6 | 152 | 1.252e-05 | 2.199e-05 | 1.199e-05 | 1.615e-05 |
| 4 | power | 16 | direct | 0 | 0 | 0 | 4.184e-07 | 8.509e-07 | 4.464e-07 | 7.027e-07 |
| 4 | power | 16 | rebuilt | 0 | 0 | 0 | 1.004e-06 | 1.260e-06 | 1.004e-06 | 7.135e-07 |

At 16 bits the rebuilt nonlinear levels preserved all tested rankings and zero statuses. This is a retrospective observation on one synthetic tile across repeated fits. The result does not establish accuracy between block centers or during a transition between levels. No runtime or visual comparison was made.

[Were the changed rankings ties?](DriftOrderFilterMargin.md)
