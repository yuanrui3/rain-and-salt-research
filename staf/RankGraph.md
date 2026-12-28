# What a single bit has to say

A complete log of sampling time and solver schedule still needs **at least seven raw readings** in this experiment. For one seven-byte record a single yes-or-no question already achieves that limit. Did the solver take one step?

We kept the [same simulated panels](RankGroup.md). Five possible times and three possible schedules give 15 contexts. Each has 32 candidates for each weather order. There are 15,360 comparisons in which the two histories have exactly the same context. No deterministic description of that context can distinguish them. At specific gains in the allowed band we found 79 inclusion-minimal sets of positions that can separate such pairs. Any valid record must touch every set. Two searches ruled out six readings. Positions 0, 3, 4, 6, 22, 41 and 61 suffice when the full context is known.

## Which contexts must get different labels?

Now fix the earlier one-step design at positions **2, 3, 4, 22, 32, 41 and 61**. Connect two contexts if an AB record in one can equal a BA record in the other, in either direction. The gain must be the same for both histories. An edge means their metadata must differ.

| Fixed raw record | Ordered pairs that can match | Edges | Connected components | Working binary partitions |
|---|---:|---:|---:|---:|
| Seven bytes | 1,396 | 50 | 1 | 1 |
| All 64 bytes | 4 | 1 | 14 | 8,192 |

For seven bytes every one-step context connects to **every** other schedule at every time. There are five vertices on one side and ten on the other. Choosing a bit for one vertex forces all the rest. For 64 bytes only contexts 2 and 12 need opposite labels. Thirteen vertices can be labeled freely. Even requiring a five-versus-ten split leaves 1,430 choices. Counts identify labels that differ only by swapping zero and one.

## What if the stored bit is damaged?

For the seven-byte design, storing the flag twice tolerates one erasure at a known location. Storing it three times tolerates one unknown substitution. These widths are minimal. The two ends of an edge need disjoint sets of possible received words. With two bits, even 00 and 11 can both arrive as 01 after one flip. Three copies let the majority decide. The total rises from 57 bits to 58 or 59, all eight bytes with independent whole-byte padding. This protects stored metadata only. It cannot correct a wrong flag supplied by the solver.

The [plan](RankGraphPlan.md), [code](rank_graph.py) and [report](rank-graph.txt) use context index three times the time index plus the schedule index. The report lists counts for smaller class sizes zero through seven. Exact inversion of rounded cells, including the upper endpoint, gave the same timed pairs as a gain sweep. Coloring each component and enumerating binary labels agreed. The counts concern possible matches, without any probability model. The lower bound assumes fixed raw positions for all contexts and excludes other encodings of the intensities.

[Which flags work when we change the seven positions?](RankFamily.md)
