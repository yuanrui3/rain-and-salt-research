# Integer archive replay of the synthetic film

The [protocol](WashTransferPlan.md) compares both event orders, both stamp branches and nine endpoints. One integer unit is 1/16 mm. The last row is a separate rounding control. Record discrepancies are binary.

| Comparison | Checked | Unequal | Largest error | First mismatch |
|---|---:|---:|---:|---|
| Composition records | 7956 | 0 | 0.000000 | — |
| Discrete depths (units) | 2036736 | 0 | 0.000000 | — |
| Scalar depths (mm) | 7956 | 0 | 0.000000 | — |
| Record flags | 144 | 0 | 0.000000 | — |
| Vector depths (mm) | 31824 | 0 | 0.000000 | — |
| Scalar contrasts (mm) | 3978 | 0 | 0.000000 | — |
| Vector contrasts (mm) | 15912 | 0 | 0.000000 | — |
| Original scalar helper (mm) | 6188 | 884 | 0.062500 | (False, 7, False, -8, -6) |
| Single wash control (mm) | 256 | 128 | 0.031250 | (1,) |

The archive missed the prescribed initial-depth comparison. The control reports the first mismatching integer input. The discrete sweep tests integer arithmetic only.

See the [seven-second discrepancy](WashTransferFailure.md). Run `python contact/wash_transfer_score.py` from the repository root.
