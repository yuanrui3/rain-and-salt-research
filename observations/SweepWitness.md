# One pair of schedules does not reverse every comparison

The [separate bounds](BalancedSweep.md) used different worst cases for different controls. We took the two assignments selected for the coarse control and applied them unchanged to main and scaled. Both assignments give 41 storm pairs to each order.

| Assigned to minimize or maximize the gap against coarse | main | scaled | coarse |
|---|---:|---:|---:|
| Minimum | -2.974 | 8.181 | -45.829 |
| Maximum | 67.689 | 93.628 | 464.620 |

Entries are packed mean squared drift of the higher weight correction minus each control, multiplied by 10⁹. Negative favors the higher weight correction. The same reassignment reversed the comparison with main and coarse. **Scaled remained ahead in both assignments.** Whether any balanced reassignment reverses all three together remains unresolved by this test.

The [records](sweep-witness.txt) encode FF, RR, FR and RF as 0, 1, 2 and 3 in original pair order. The [check](sweep_witness.py) computed each score again from individual lamps, taking the visit difference before the weather difference. These are deliberately selected assignments on inspected synthetic data. The [plan](SweepWitnessPlan.md) specified the selection rule after the separate bounds were known.
