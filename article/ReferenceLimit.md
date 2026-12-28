# What happens at the continuous solution?

Against the continuous solution of the synthetic state equations, raising the penalty **reduced** thickness contrast error by 0.001127 µm. The two-second reference gave the same direction. The ten-second reference gave the opposite direction. The uncorrected solver remained more accurate than either fit on thickness.

The forecasts and their coverage inputs stayed fixed. We integrated the target through the initial event, the two reordered events and the common interval. The target still used eight-bit signals for analytic shading. Refining the dynamics does not remove quantization.

| Forecast | Thickness contrast error (µm) | Roughness contrast error (×10⁶) | Normal contrast error (×10⁶) |
|---|---:|---:|---:|
| Uncorrected | 0.360288 | 307.283 | 76.294 |
| Lower weight | 1.620827 | 430.368 | 87.874 |
| Higher weight | 1.619701 | 414.995 | 88.373 |

These are mean absolute errors in the wet-first minus dry-first response. Normals use Euclidean distance between vector contrasts. Differences use unrounded values. Compared with ten-second replay, the continuous solution changed the coverage byte and effective gate in two histories and changed no frost bytes. Compared with two-second replay it changed one coverage byte and gate and no frost bytes. Neither comparison changed any pair’s roughness or normal preference. Thickness preference changed in one pair relative to ten seconds and none relative to two seconds.

## Allow each storm its own reference discrepancy

Suppose the scoring target for each storm could lie anywhere between its fixed-step and continuous thickness contrasts. Both schedules and both fits must use the same target for a given storm. We report the range of higher-minus-lower error gaps in µm. Negative favors the higher weight.

| Fixed step | Simple bound | Tight range |
|---|---:|---:|
| 10 s | [−0.087071, +0.084818] | [−0.001127, +0.001284] |
| 2 s | [−0.018321, +0.016068] | [−0.001127, −0.000649] |

Intervals are rounded to the nearest displayed digit. The simple bound adds and subtracts twice the average absolute target change from the continuous-reference gap. It follows from the triangle inequality for the two errors. It cannot resolve the ranking in either row.

For the tight range we first average each storm’s two schedule gaps as functions of the **same** target. This piecewise linear function can attain each extreme at an endpoint or at one of the four predictions inside the interval. We check those points before averaging the separate minima or maxima across storms. Direct rescoring attained both bounds. At two seconds even the largest gap is negative throughout this family of targets.

This is a deterministic sensitivity calculation. The independently selected targets need not come from a common simulator. The two discrete references do not necessarily bracket the continuous answer. On this run 79 continuous contrasts fell outside their discrete span, including 52 by more than 10⁻⁹ mm. The strict count can depend on floating-point rounding. The comparison gives no guarantee for other step sizes or real ice.

## Checks and correction

The first implementation mistakenly included an extra weather event after the assessment. We discarded those results. The corrected replay explicitly stops after four events and reproduces both fixed-step trajectories at every boundary before evaluating the continuous target. A separate 64-digit decimal solution checked heat, rime and both material codes across all 328 histories. The maximum absolute state discrepancy was below 10⁻¹⁰. Tests also covered melting, freezing, retained ice, liquid water, splitting each event into eight and conflicting schedule optima on a small example.

[Design](ReferenceLimitPlan.md) · [Computation](reader_limit.py) · [Scores](reader-limit.txt) · [Independent checks](test_reader_limit.py) · [Why one changed preference was insufficient](ReferenceProjection.md)

[Why the coarse solver has two scores](ReferenceBridge.md)
