# A similar count can hide a change in which examples reverse

In the [one-code comparison](DriftOrder.md) C, the neural normal reversed the drift ranking in 51 of 11,772 probes. Rounding the output components to binary16 and normalizing the widened vectors gave 55 reversals. **Only 44 survived from the original 51.** Seven disappeared and eleven appeared elsewhere.

| Normal output in C | Original reversals retained | New reversals | Original reversals lost |
|---|---:|---:|---:|
| Analytic, binary16 | 0 | 10 | 0 |
| Analytic, binary16 then normalize | 0 | 0 | 0 |
| Neural, binary16 | 43 | 20 | 8 |
| Neural, binary16 then normalize | 44 | 11 | 7 |

Normalizing after widening removed all ten newly introduced reversals for the analytic normals in C. It did not restore the neural labels. With binary32 every label in both comparisons and all output channels agreed with the original evaluation, with or without normalization.

## A sufficient margin

At any one code, measure the change in the stacked output by its root mean square over sites, using Euclidean distance for normals. Let ε be the largest such change over all codes. The signed drift vector combines four outputs with unit coefficients. The triangle inequality limits its displacement to 4ε. Its length can move by at most that amount, so a difference between two such lengths can move by at most 8ε.

An original gap farther than 8ε from both decision thresholds must keep its label in exact arithmetic. We added 10⁻¹⁵ to the required margin in this numerical check. For neural normals in C this certified zero of the binary16 labels before normalization and 2,455 after normalization. Failing the margin test leaves the result open. It does not imply a change.

We [specified the test](DriftOrderStoragePlan.md) after seeing the original grid. The [full table](drift-order-storage.txt) records each transition from agreement (A), tie (T) or reversal (R) to its new label. All calculations after storage use binary64. The [independent check](test_drift_order_storage.py) packs each component separately and compares the two schedule increments. This tests storage precision on a fixed grid, without filtering, image formation or player observations.

[What changed on the inspected weather pairs?](DriftOrderPairs.md)
