# Mean roughness contrast rose although no retained site increased

[Plan](BoundaryCohortPlan.md) · [All transitions](foot-boundary-cohort.txt) · [Calculation](foot_boundary_cohort.py) · [Scalar checks](test_foot_boundary_cohort.py)

Between 11 and 12 seconds, mean absolute roughness contrast between the two event orders rose from 0.03918 to 0.04480. But only 56 of the 110 locations still had film in both orders. Of those 56, **24 decreased, 32 were unchanged and none increased** within a tolerance of 10⁻¹².

We recomputed the 11-second mean on just those 56 locations. The change from selecting them exceeded the entire observed increase. At those same locations the mean then fell. For normal vectors, selection and the change at fixed locations worked in the same direction.

| Change from 11 to 12 seconds | Observed | Selecting survivors at 11 s | Change on those sites | Up / down / tied |
| --- | ---: | ---: | ---: | ---: |
| Absolute roughness contrast | +0.005615 | +0.006694 | −0.001079 | 0 / 24 / 32 |
| Normal vector distance | +0.000424 | +0.000247 | +0.000177 | 12 / 12 / 32 |

For an earlier set A and later subset B, insert the earlier mean on B between the two observed means. The resulting differences add exactly before rounding. The analysis includes unaffected sites. No other tested transition with remaining film reversed the sign. When the remaining set is empty the comparison is unavailable.

This retrospective check uses future membership. It diagnoses a change in what gets averaged. It does not estimate future survival or perceptual visibility. The [boundary counts](Boundary.md) and the all-site film difference capture information lost by either shared-film mean. [Changing the detail seed](BoundaryPhase.md) preserved the roughness reversal in all 200 alternatives.
