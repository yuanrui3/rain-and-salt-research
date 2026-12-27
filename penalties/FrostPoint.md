# A point prediction missed 24 changes in the unresolved group

At eight bits the [signed interval method](FrostSigned.md) left 71 of 164 synthetic storm pairs undecided. Predicting a single label from the local slope gave the wrong joint decision on **24 of those 71**. All 24 predicted agreement with continuous frost when at least one rounded ranking differed. At sixteen bits the point approximation matched every measured label.

## One slope per continuous input

We differentiated the same neural material at the continuous frost value, multiplied that slope by the signed rounding displacement and added the result to the continuous output. We left the linearized normal and roughness unchanged after addition. Neither arm landed on an exact clipping boundary. The two depths reuse the same derivatives.

The joint question is whether either channel changes its higher, tied or lower drift label. The point method can correctly predict that a pair changes while naming the wrong new label. For example, a predicted reversal and a measured tie both differ from an originally positive ranking.

| Bits | Group | Pairs | False agreement | False change | Wrong roughness | Wrong normal | Either wrong |
|---|---|---:|---:|---:|---:|---:|---:|
| 8 | All | 164 | 24 | 0 | 54 | 45 | 54 |
| 8 | Resolved | 93 | 0 | 0 | 0 | 0 | 0 |
| 8 | Unresolved | 71 | 24 | 0 | 54 | 45 | 54 |
| 16 | All | 164 | 0 | 0 | 0 | 0 | 0 |
| 16 | Resolved | 164 | 0 | 0 | 0 | 0 | 0 |
| 16 | Unresolved | 0 | 0 | 0 | 0 | 0 | 0 |

The last row is empty. No success rate can be estimated there. Both the predicted point gaps and the measured gaps lay inside the signed intervals in every comparison. The two gaps can still fall on different sides of a decision boundary.

| Bits | Largest roughness gap error × 10⁶ | Largest normal gap error × 10⁶ |
|---|---:|---:|
| 8 | 0.853128916 | 0.334170685 |
| 16 | 0.000010819 | 0.000004251 |

## What work is required?

Starting from continuous outputs, direct replay takes one three-layer forward pass per depth. The point calculation as written recomputes the continuous forward pass and propagates a tangent alongside it once for both depths. The signed method propagates lower and upper values and derivatives through all three layers for each depth. Each interval affine operation here uses four matrix products with positive and negative weight parts, separately for values and slopes. Validation and the unsigned control require additional work. No timing comparison follows from the label counts.

The [design](FrostPointPlan.md) uses the same inspected storms. Run `python -B penalties/test_frost_signed.py` for the [point calculation](frost_point.py), signed comparison and [controls](test_frost_signed.py). These results do not establish a runtime advantage or a perceptual threshold.
