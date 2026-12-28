# Why does the same coarse solver have two error scores?

**Changing only the reference material cut the measured normal error by more than half.** The forecast, predicted frost and coverage stayed fixed. The lower score answers a different question about how much error survives when the same shading function processes both physical states.

The [continuous target comparison](ReferenceLimit.md) and [earlier weather study](../inheritance/Results.md) both use a coarse forecast during the final interval and continuous reference dynamics in one of their comparisons. They differ in three choices.

| Choice | Rescore the original forecast | Recompute from a refined starting state |
|---|---|---|
| Forecast state before the skip | Ten-second replay | Replay at the reference resolution |
| Coverage applied to forecast | Ten-second reference | Scoring reference |
| Material applied to scoring reference | Analytic | Same neural function as the forecast |

The last column corresponds to the **FC** path in the earlier study. Its first letter indicates fine integration before the skip and the second indicates coarse integration during the skip. Both columns use packed frost and score every site, including those without coverage.

![Normal error falls from 76.29 to 36.64 millionths for an unchanged forecast when the target switches from analytic to neural shading. Thickness error stays at 0.360288 µm.](reader-bridge.svg)

## What changes the score?

Start with the first row of the figure. The first three weather events use ten-second steps. The final event uses one step on each side of the early or late update. Keeping that forecast fixed, we change the target material from analytic to neural. Mean normal contrast error falls from 76.29 to 36.64 millionths. **No physical update changed.**

Moving down the rows changes the forecast. Replaying the first three events continuously reduces thickness contrast error from 0.360288 to 0.322292 µm. Supplying the continuous reference coverage then affects the shading alone. All three rows use a neural forecast and the same continuous physical target. The normal score is a Euclidean distance between vector contrasts, without conversion to degrees.

## Does the order of the three changes matter?

We started from the left protocol column and made the three changes in each of six orders. Each entry is the mean incremental change in error over these orders. Negative values mean the score fell. The contributions add to the full change before rounding.

| Reference step | Change | Thickness (µm) | Roughness (×10⁶) | Normal (×10⁶) |
|---|---|---:|---:|---:|
| 2 s | Forecast prefix | −0.030393 | −0.573 | −1.216 |
| 2 s | Forecast coverage | 0.000000 | −0.865 | −0.115 |
| 2 s | Target material | 0.000000 | −26.028 | −39.094 |
| Continuous | Forecast prefix | −0.037995 | −0.573 | −1.216 |
| Continuous | Forecast coverage | 0.000000 | −1.411 | −0.187 |
| Continuous | Target material | 0.000000 | −25.972 | −39.079 |

For the continuous reference the reduction in normal error from changing the target material ranged from 38.39 to 39.77 millionths across orders. Even the smallest reduction exceeded the largest reduction from changing the prefix or coverage. This comparison describes these scoring choices on the same synthetic cases. It cannot establish how closely either material resembles real ice.

## What was checked

We kept both weather orders, both schedules, 16 registered sites and all 164 storm pairs. Each score compares wet-first minus dry-first predictions with the same signed difference in the target. We took absolute errors or vector lengths before averaging. We matched the earlier results by schedule and the rescoring results by their published means. Scalar stepping and direct site evaluation checked the new comparisons. We also checked the order averages by counting the subsets of changes made before each switch.

[Design](ReferenceBridgePlan.md) · [All 36 comparisons and ranges](reader-bridge.txt) · [Replay](reader_bridge.py) · [Independent checks](test_reader_bridge.py) · [Figure](reader_bridge_plot.py)
