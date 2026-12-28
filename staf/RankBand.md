# One bit of timing information separates all four ambiguous pairs

Across the full gain band from 0.999 to 1.001, the 64-byte panel admitted four ambiguous pairs out of 230,400. Every one compared a reading **15 seconds** after the skip in AB with a reading **225 seconds** after the skip in BA. A single bit indicating whether the observation came at 225 seconds rules out all four. The bit must be available independently of the history label.

| What must agree between explanations | Ambiguous timed pairs with four lamps | With five lamps |
|---|---:|---:|
| No additional metadata | 4 | 4 |
| Surface identity | 4 | 4 |
| Material source | 2 | 2 |
| Physical update schedule | 0 | 0 |
| Time of observation | 0 | 0 |

These are counts for linear eight-bit readings. Under nine-bit rounding no pair could match in this band, even with no additional metadata. The [earlier threshold](RankCause.md) accounts for two of the four eight-bit pairs. We allow a different shared gain for each comparison. Counting a pair once if it matches at any gain gives no probability of confusing it.

The same four pairs also compared different schedules. The first witness has AB index 46 and BA index 42. Both identify surface 7, with continuous replay for AB and one update for BA. A bit indicating continuous replay works across the inspected band. This is an alternative to the time bit. Both rules were derived on this finite collection of synthetic histories.

## How the check works

Each explanation uses one of five observation times for all lamps. For the two histories to agree, one gain must work for all their coordinates. We first discard pairs that cannot agree even if each endpoint could vary independently over the gain band. Then we intersect the remaining half-open gain intervals on which a particular code is possible in both explanations. A second calculation enumerates every quantization event for each surviving pair, with both gain endpoints included.

For each type of metadata, connect two labels if a pair with those labels can match. A self-loop makes the metadata insufficient. Otherwise a color shared only by nonadjacent vertices identifies a valid group. The assignments in the [report](rank-band.txt) meet the lower bound from a clique in every case. Time labels follow 15, 85, 120, 155 and 225 seconds. Schedule labels refer to one step, four steps and continuous replay. Joint labels list schedules within time. Equality masks use the [pointwise convention](RankCause.md).

The [plan](RankBandPlan.md) and [calculation](rank_band.py) concern full panels. The time bit does not by itself establish that a short record will work. The check excludes times between the five readings, independently drifting gains and uninspected surfaces.

[How many raw bytes does the label save?](RankBit.md) The answer depends on [which schedule it identifies](RankGroup.md).
