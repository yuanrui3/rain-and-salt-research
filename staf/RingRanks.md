# Two bright readings separate the histories when the surface is known

Keep the **second brightest byte under lamp 1** and the **brightest under lamp 2**, numbering lamps from zero. With unit gain and known surface identity, these two values separated all 576 opposing pairs on the 16 synthetic training surfaces. The positions were chosen and scored on the same examples. This is a retrospective record design.

| Ranks saved under every lamp, starting at zero | Pairs admitting a match | Surfaces admitting a match |
|---|---:|---:|
| 7 | 576 | 16 |
| 7 and 8 | 552 | 16 |
| 0 and 15 | 12 | 2 |
| 14 and 15 | 0 | 0 |

The counts hold with four and five lamps. If every lamp must retain the same ranks, 14 and 15 form the only smallest successful subset. Keeping every value from lamp 1 also works. Selecting individual positions saves 62 of 64 bytes or 78 of 80 bytes per panel, excluding all labels, calibration, position tables and model costs. Finding a bright rank still requires access to the other readings.

## Why two positions are enough and one is insufficient

We sort the sixteen true brightnesses under each lamp. Both endpoints of the allowed code intervals increase weakly in that order, even with ties. The kth sorted code therefore lies between the kth lower and upper endpoints. For two explanations to agree on selected ranks, their intervals must overlap there. That is also sufficient. Choose the larger lower endpoint at each selected rank. These choices never decrease. Fill intervening ranks in each explanation with its own lower endpoint or the previous value, whichever is larger. Neither exceeds the current upper endpoint. Each resulting sorted list is attainable.

Each opposing pair now supplies a set of positions where intervals are disjoint. The retained positions must hit all such sets. One pair can be separated only at positions {14,30,62}, another only at {31,47,63}, using position 16 × lamp + rank. These sets are disjoint. Positions 30 and 47 together hit every pair. This proves optimality among selections of raw sorted bytes for the stated question. A decoder with unrestricted preprocessing could simply save a decision.

The [implementation](ring_ranks.py) checks small panels by exhaustive generation and tests all 65,536 common rank subsets. See the [plan](RingRanksPlan.md) and [results](ring-ranks.txt). When [surface identity is hidden](RingUnlabelled.md), even all the sorted readings sometimes fail.
