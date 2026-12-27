# Separating a changed score from a changed prediction

When we replaced the scoring labels on the excluded nights, the scalar forecasts and both materials’ predicted lighting interactions stayed **bitwise identical**. Absolute errors changed because the target changed. In contrast, removing the arrival reading changed the predictions of the method that uses it and left the other method unchanged.

We used the [generated records](Boundary.md) through the two-second file interface. Each of four folds excluded 128 invented nights. Within each night the interaction is the difference between two weather orders in the effect of defrost. We used all 64 sites and twelve lights on the original surface assignment. The values below are ranges of maxima over folds and applicable methods. They measure sensitivity to the intervention, with no interpretation as typical forecast accuracy.

| Replacement on excluded nights | Quantity | Range of maximum absolute changes |
|---|---|---:|
| Zero both post-arrival labels under both orders | Absolute lighting error | 0.5300 to 0.6640 |
| Zero arrival frost for the method using it | Predicted lighting interaction | 0.1804 to 0.3395 |
| Deliberately supply the scoring labels as material inputs, then zero them | Predicted lighting interaction | 0.5925 to 0.6631 |

The last row is an intentional failure control. Neither of the two clean prediction paths receives that substitution. The test checks numerical dependence on these particular changes. A dormant or ignored input could still be read. An [archive lookup example](OriginCache.md) shows a different problem that can survive agreement between action branches.

Run `python -B availability/test_lighting_boundary.py` and `python -B availability/lighting_boundary_score.py`. The [full output](lighting_boundary.txt) gives maximum changes in scalar frost, predicted lighting interaction, analytic target interaction and absolute lighting error for each fold, change, forecast and material. The control rows give only the predicted interaction change. [Fixed checks](LightingBoundaryPlan.md).
