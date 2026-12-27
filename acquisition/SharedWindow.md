# One calibration can reverse six of eleven exposure choices

At 0.1% gain uncertainty, **each of 11 duration pairs could individually switch its preferred exposure, but no single calibration could switch more than six**. The same setting reversed those six for both the analytic and neural materials. Raising the tolerance tenfold left the maximum unchanged.

This [retrospective check](SharedWindowPlan.md) uses the same [synthetic duration grid](WindowResults.md). The [individual intervals](WindowGain.md) let the worst setting differ by duration. Here the four row gains stay fixed across durations, exposures and all 64 channels. For the joint count they also stay fixed across materials, and a duration counts only when both reverse. The target is the weather interaction at the closing instant. We leave out the nominal tie at k = 3.

## Achievable counts

Each row reports a separate maximum within its budget. Signs indicate adding or subtracting the full tolerance from unit gain. The order is one step AB, one step BA, four steps AB, four steps BA. AB and BA denote the two weather orders.

| Tolerance | Individually possible | Analytic | Neural | Both together | Gain changes | Reversed k |
|---|---:|---:|---:|---:|---|---|
| 0% | 0 | 0 | 0 | 0 | 0000 | None |
| 0.01% | 7 | 4 | 4 | 4 | +−−+ | 2, 5, 9, 14 |
| 0.1% | 11 | 6 | 6 | 6 | ++−+ | 2, 5, 9, 11, 12, 14 |
| 1% | 11 | 6 | 6 | 6 | ++−+ | 2, 5, 9, 11, 12, 14 |

The individual column counts possible reversals separately for each material. The counts agree. It bounds the joint count from above but gives no common setting by itself.

## Why seven cannot reverse at 1%

For each duration compute the difference in interaction mean squared errors, 120 s minus 90 s. Multiply by the negative of its original sign. A positive margin above 10⁻¹⁶ means a strict reversal. The squared reference term cancels between exposures, so this margin is affine in the four gains.

For any two durations, if both reverse then every weighted average of their margins must also exceed the threshold. Here are five disjoint pairs. For each, multiply the first margin by the listed weight and the second by one minus that weight. Even the **largest** weighted average on the 1% box is negative. The smaller 0.1% box inherits every exclusion.

| Pair of k values | Analytic weight | Neural weight |
|---|---:|---:|
| 2 and 4 | 0.9185 | 0.9184 |
| 5 and 6 | 0.42 | 0.42 |
| 7 and 9 | 0.68 | 0.68 |
| 10 and 11 | 0.74 | 0.736 |
| 12 and 13 | 0.74 | 0.74 |

At most one duration from each pair can reverse. The remaining duration, 14, adds at most one. The settings above reach six. At 0.01% the four durations 7, 11, 12 and 13 cannot reverse individually. The pairs (2, 4), (5, 6) and (9, 10) exclude three more simultaneous reversals with respective weights 0.9, 0.4 and 0.2 for both materials. This leaves at most four.

## Verification

The [search](shared_window.py) tries gain corners for lower bounds. A corner search alone cannot establish the maximum count. For upper bounds it finds conflicts between margins. The maximum weighted margin equals the weighted intercept plus the tolerance times the sum of absolute weighted coefficients. This is piecewise linear in the weight. It suffices to check the endpoints and weights where a coefficient changes sign.

We selected the short list and rounded weights after searching. The [independent check](test_shared_window.py) computes the two errors directly using scalar shading and bisection of byte transitions. It verifies the weighted exclusions at all 16 corners, sufficient for each affine average throughout the box. It also checks the full conflict list against all 2,048 subsets and verifies the reported witnesses. Component margins agreed within 10⁻¹⁷. All lower and upper counts met.

These are numerical bounds on what one repeating pattern of reference errors could do. They give no frequency of reversals, no evidence of actual instrument drift and no robustness guarantee for other weather or scenes.
