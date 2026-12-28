# Does widening the normalization arithmetic matter?

[Plan](DriftOrderArithmeticPlan.md) · [Integer results](drift-order-arithmetic.txt) · [Calculation](drift_order_arithmetic.py) · [Independent checks](test_drift_order_arithmetic.py)

Across all 23,928 permitted input triples counted by site and key, widening to binary32 for normalization kept the pooled squared drift difference positive under every consistent rounding table. Rounding the result back to half also preserved this sign. Performing the entire normalization in half allowed a reversal. The nearest-even input control remained positive on every path.

| Path | Minimum | Maximum | Nearest input | Sites allowing either sign |
| --- | ---: | ---: | ---: | ---: |
| Binary32 | 2.160904e-09 | 6.316463e-09 | 4.096214e-09 | 0 |
| Binary32 then half | 2.737583e-09 | 6.458148e-09 | 4.328018e-09 | 0 |
| Half throughout | -4.542184e-10 | 1.017802e-08 | 4.212606e-09 | 4 |
| Raw half | -4.302098e-08 | 6.906529e-08 | 4.328018e-09 | 16 |

Only the widened path without repacking meets the [uniform error budget](DriftOrderError.md). The positive repacking result illustrates why missing a sufficient bound alone cannot establish a reversal. All extrema use exact scoring after the specified rounded operations, keeping the same keys and 164 inspected pairs. Integer midpoint comparisons check each arithmetic operation, and a separate elimination order checks the extrema. These CPU paths provide a regression fixture. They do not establish the behavior of a graphics driver, reciprocal square root approximation or actual rendered scene.

[How do the arithmetic paths interact with training folds?](DriftOrderFolds.md)
