# Choosing the table directly on its storage grid

At radius two the smallest tested precision that fits is 32 bits. The smallest passing packed table occupies 245,780 bytes at 32 bits per entry.

The [protocol](Plan.md) allows 45,247 liquid records. Each record restores one common heat under all three forecasts. A radius of two allows up to two changed timestamps out of 721 in each forecast for each initial heat.

An impossible cell contains inputs that cannot share any available reconstruction. Adding records on that grid cannot fix the problem. An over-budget design is feasible with more records. Counts include the reachable singleton at zero if selected. Costs exclude the per-cell save, code and alignment.

| Radius | Bits | Aligned cuts | Unattainable paths | Minimum records | Bytes | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 16 | 0 | 182,106 | — | — | Impossible cell |
| 1 | 24 | 0 | 2,666 | — | — | Impossible cell |
| 1 | 32 | 0 | 10 | 65,222 | 521,772 | Over budget |
| 1 | 48 | 0 | 0 | 65,222 | 782,658 | Over budget |
| 2 | 16 | 0 | 182,106 | — | — | Impossible cell |
| 2 | 24 | 0 | 2,666 | — | — | Impossible cell |
| 2 | 32 | 0 | 10 | 30,723 | 245,780 | Fits |
| 2 | 48 | 0 | 0 | 30,723 | 368,670 | Fits |

## What is lost when a cut is unavailable?

Without exact grid coincidences each adjacent pair of paths must share a record at the transition. The [edge cover](README.md) gives the minimum with this condition and otherwise unrestricted center paths. The difference column measures its additional cost over unrestricted common heat.

| Radius | Unrestricted | Edge cover | Difference |
| --- | --- | --- | --- |
| 1 | 51,574 | 65,222 | 13,648 |
| 2 | 27,217 | 30,723 | 3,506 |

Including domain endpoints, a certified lower bound on path width is 11129004441991040561/6250000000000000000000000000000 in initial heat units. The first p with 1/(2^p−1) strictly below this bound is 40. This is sufficient for every path to contain a grid point. If the grid also avoids all cuts, the edge and grid minima agree.

## First impossible cells

A and B are the earliest and latest paths in the cell. Center indices must lie between low and high inclusive. An inverted interval is empty. The last two columns give the largest attainable index below low and the smallest at or above low. A dash denotes absence. Indices start at zero.

| Radius | Bits | Cell | A | B | Low | High | Below | At or above |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 16 | 1 | 0 | 7 | 4 | 2 | 0 | 7 |
| 1 | 24 | 3,973 | 108 | 110 | 109 | 109 | 108 | 110 |
| 2 | 16 | 1 | 0 | 7 | 2 | 4 | 0 | 7 |
| 2 | 24 | 36,504 | 1,027 | 1,030 | 1,028 | 1,029 | 1,027 | 1,030 |

These are guarantees on synthetic material symbols. The optimization does not use shading magnitudes. It measures neither visibility nor runtime.
