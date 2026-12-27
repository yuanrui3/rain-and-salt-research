# Defrost under nine diffuse lamps

**Does compact win all 144 comparisons? No.** The largest compact minus full difference was +7.8054202902e-08 at 75+Y (1, 3).

The [protocol](DefrostLightPlan.md) reuses synthetic training nights and varies a single lamp. Each row counts origins at which the compact method had lower, tied or higher squared error in the change from parking to idling with automatic defrost. Signed counts omit the clamp.

| Lamp | Lower | Tied | Higher | Signed lower | Signed tied | Signed higher |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Z | 5 | 0 | 11 | 5 | 0 | 11 |
| 45+X | 16 | 0 | 0 | 16 | 0 | 0 |
| 45+Y | 15 | 0 | 1 | 15 | 0 | 1 |
| 45-X | 15 | 0 | 1 | 15 | 0 | 1 |
| 45-Y | 15 | 0 | 1 | 15 | 0 | 1 |
| 75+X | 16 | 0 | 0 | 16 | 0 | 0 |
| 75+Y | 15 | 0 | 1 | 15 | 0 | 1 |
| 75-X | 16 | 0 | 0 | 16 | 0 | 0 |
| 75-Y | 15 | 0 | 1 | 15 | 0 | 1 |

Across lamps and origins, counts for full, compact and reference were 0, 0, 0 below zero and 0, 0, 0 within 10⁻¹² of zero. These counts can overlap. Each method contributes 150,994,944 endpoint projections, including repeats across origins.

The [table](defrost_light.txt) includes both sets of losses. These unit diffuse responses do not measure rendered image quality or generalization to new storms.
