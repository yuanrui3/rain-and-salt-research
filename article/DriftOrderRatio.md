# Does the recovered drift have the right magnitude?

[Follow-up plan](DriftOrderRatioPlan.md) · [All signatures](drift-order-ratio.txt) · [Calculation](drift_order_ratio.py) · [Full replay check](test_drift_order_ratio.py)

We selected the [30 known losses](DriftOrderLoss.md) after observing the [nonlinear grid counts](DriftOrderPower.md). Ratio compares decoded drift RMS with its original value. Relative error divides the length of the error vector by the original length, retaining all 16 sites and all three coordinates. A ratio near one can still hide changes in direction or location.

| Pair | Dry-first codes | Count | Bits per coordinate | Ratio | Relative error | Failures |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 5 | 1 → 0 | 11 | 12 | 2.025582 | 1.277590 | 11 |
| 5 | 1 → 0 | 11 | 16 | 1.014354 | 0.071055 | 0 |
| 55 | 1 → 2 | 15 | 12 | 1.057352 | 0.282863 | 0 |
| 55 | 1 → 2 | 15 | 16 | 1.007931 | 0.019883 | 0 |
| 55 | 2 → 1 | 4 | 12 | 1.057352 | 0.282863 | 0 |
| 55 | 2 → 1 | 4 | 16 | 1.007931 | 0.019883 | 0 |

All 11 failures came from one repeated signature with original RMS only 1.041381 × 10⁻⁸. At 16 bits every selected case passed the illustrative screen of ratio in [0.5, 2] and relative error at most 0.5. Neither the frequency nor the thresholds measure perceptual quality.
