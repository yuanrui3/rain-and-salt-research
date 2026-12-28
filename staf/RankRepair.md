# One more registered byte covers the tested times

All nine smallest designs for the [central reading](RingPixels.md) lost the weather-order distinction on the [five-time grid](RankTime.md). Even the best of the nine allowed a match on 49 of 230,400 comparisons, involving ten different candidate pairs. The first six-byte design allowed 435 matches involving 88 pairs.

Appending **site 13 under lamp 2** to that first design eliminates all 435 matches. Two different single-byte additions work. The two indices start at zero. We chose the extra position after seeing the failures, using all the same training surfaces and times.

| Allowed times | Minimum registered bytes | Number of smallest designs | Comparisons |
|---|---:|---:|---:|
| Both at 120 seconds | 6 | 9 | 9,216 |
| Both at one of five common times | 7 | 24 | 46,080 |
| Each at any of five times | 7 | 18 | 230,400 |

Redesigning the record from scratch therefore saves no bytes over extending the first six. The first minimum design in site then lamp order works in both seven-byte rows. Its positions are (0,3), (1,0), (1,2), (5,1), (10,0), (10,1) and (13,1). Keeping all four lamps at each selected site requires five sites, or 20 bytes. Keeping all sites under one lamp requires 16 bytes. Only lamp 1 works alone.

## A lower bound without searching every seven-byte selection

Every successful design for the grid must work at the central reading. There the [six disjoint constraints](ring-pixels-complete.txt) require six positions, and only nine six-position sets work. None of the nine survives even the common-time requirement, as checked by the minimum search and its independent exclusion of sizes through six. The seven-position examples supply the upper bound.

Each pair imposes a list of positions whose admissible intervals are disjoint. We encode each list as a 64-bit mask, with bit 4 × site + lamp, and verify the mask against integer arithmetic on the underlying binary64 brightnesses. For selection we keep only distinct minimal lists. For counting failures we restore every comparison. To count designs exactly, choose the first retained position in an outstanding list and forbid earlier positions in that list in the corresponding branch. This partitions all covers.

The [calculation](rank_repair.py) checks all reported first solutions and gives a failure after removing each necessary byte. The [report](rank-repair.txt) and [plan](RankRepairPlan.md) cover only raw selections for this synthetic weather-order question. Storage for the common model, position table and calibration is excluded. No continuous-time or new-surface guarantee follows.

[Enumerating every seven-position candidate](RankCount.md) confirms both optimum counts and identifies which additions work only at matched times.
