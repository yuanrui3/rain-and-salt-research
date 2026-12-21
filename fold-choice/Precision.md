# Did the same splits favor the same fit at both precisions?

**Eleven of 32 alternative splits reversed both material comparisons when we rounded frost to eight bits.** Two more reversed one comparison. Counting increases at each precision separately hides these changes.

This is a retrospective pairing of the [existing scores](scores.txt). Every column uses the same 164 synthetic storm pairs. The columns change which storms trained each fit. Within a column only the precision of the frost supplied to the fixed neural material changes. The comparison is the higher penalty's RMS drift minus the lower penalty's. Lower drift means less sensitivity to moving the intermediate update. The [original analysis](Results.md) explains why this differs from accuracy.

![The original assignment and 32 alternatives, grouped by how many drift comparisons reverse with rounding. Thickness drift falls in every split.](precision.svg)

## From continuous to eight-bit frost

The two material channels are roughness and shading normal. Each cell counts alternative splits. Split 0, the original assignment, is shown separately in the figure and excluded from these counts.

| Continuous result | Both fell with eight bits | Both rose with eight bits |
|---|---:|---:|
| Both fell | 5 | 3 |
| Roughness fell and normal drift rose | 1 | 1 |
| Both rose | 8 | 14 |

Both drifts switched from higher to lower on splits 6, 15, 20, 21, 22, 23, 28 and 29. Both switched from lower to higher on splits 5, 19 and 31. Split 8 reversed only roughness. Split 14 reversed only normal drift. There were no ties under the original 10⁻⁹ rule.

The original split gave more drift in both channels at both precisions. Fourteen alternatives repeated this result. Five gave less drift in both channels at both precisions. The higher weight reduced thickness drift throughout. Thus neither the direction of the thickness comparison nor the marginal counts for the material reveal which splits change their interpretation after rounding.

These counts describe overlapping partitions of the same sample. They do not estimate how often new storms would reverse a comparison, establish a perceptual difference, or demonstrate a cost of rounding for either fit on its own.

Run `python fold-choice/precision_figure.py` to regenerate the SVG and `python fold-choice/test_precision.py` to check the pairing, table and figure against the archived RMS values.
