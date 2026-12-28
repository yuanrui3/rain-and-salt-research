# What made the full panel fail?

At the [first gain where even 64 readings can match](RankFrontier.md), two pairs of timed candidates were ambiguous. **Both pairs used the same surface on the two sides.** Both needed the freedom to vary the physical update schedule and acquisition time between explanations. One pair still matched with the same material source.

The first match was between AB candidate 47 at 15 seconds and BA candidate 42 at 225 seconds. Both use surface 7. With eight-bit readings and unit gain, two coordinates separated these candidates. At a common gain of approximately 1.000710, neither did. At site 13 under lamp 1, an interval endpoint reached the half-step for code 63 exactly.

| Measurement at the exact threshold | Ambiguous timed pairs, four lamps | Ambiguous timed pairs, five lamps | Separating side readings for the first pair |
|---|---:|---:|---:|
| Eight-bit linear | 2 | 2 | 0 |
| Nine-bit linear | 0 | 0 | 7 |
| No rounding | 0 | 0 | 11 |

Adding the overhead lamp left both matches intact. At this particular gain, changing the quantizer to nine bits removed both. This check does not establish what happens at other gains. Quantizers with denominators 255 and 511 do not have nested cells.

The [report](rank-cause.txt) lists 16 counts per row. Column index zero imposes no equality requirements. Add 1 for the same surface, 2 for the same physical update schedule, 4 for the same material and 8 for the same observation time. Each candidate index is six times the surface index plus twice the schedule index plus the material index. The first two lines after each gain heading that begin with “lamps” cover the side and augmented panels. The column labelled “levels” gives the maximum code, with zero denoting continuous readings.

The [plan](RankCausePlan.md) was written after seeing the full-panel failure. The [code](rank_cause.py) uses rational intervals and checks quantized matches independently through code membership. This is a pointwise comparison on 230,400 synthetic timed pairs.

[Across the entire gain band](RankBand.md), the two threshold matches become four. A single timing bit rules them out on full panels.
