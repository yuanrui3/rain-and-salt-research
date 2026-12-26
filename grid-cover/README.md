# Design the table on its storage grid

The [rounding study](../finite-save/Plan.md) fixes the blocks before rounding. Here the available endpoints and reconstructed heats constrain the design from the start. We want to distinguish three possible failures. The storage grid may be too coarse for even one interval. The minimum number of records may exceed the available budget. Or a usable design may exist even when rounding another design loses its guarantee.

## A smaller table can give a stronger guarantee

**Choosing a 32-bit table directly restored the two-observation guarantee.** Simply rounding the earlier table to 48 bits per entry still allowed a third observation to differ. The optimized table uses 80,818 fewer bytes, about 25% less shared storage. Both designs use two bytes per liquid cell. Neither figure includes search code or alignment.

| Design | Records | Shared table bytes | Worst mismatches out of 721 |
|---|---:|---:|---:|
| Rounded, 32 bits | 27,217 | 217,732 | 3 |
| Rounded, 48 bits | 27,217 | 326,598 | 3 |
| Designed on grid, 32 bits | 30,723 | 245,780 | 2 |
| Designed on grid, 48 bits | 30,723 | 368,670 | 2 |

The 32-bit design uses more records than the rounded 32-bit table. What it buys is a worst-case guarantee over every initial heat under three constant forecasts. The guarantee concerns changes in material inputs. The [rounding study](../finite-save/Results.md) found that the third mismatch at 48 bits was confined to a tiny range. The table comparison establishes no perceptual benefit.

The unrestricted optimum was 27,217 records. The edge constraint below raises it by 3,506 records whenever no transition coincides with a grid point. This explains the entire increase at 32 and 48 bits. Ten paths contain no grid point at 32 bits, yet the design still reaches that lower bound.

[Full counts and certificates](Results.md) · [Frozen protocol](Plan.md) · [Scoring code](evaluate_grid.py)

The [shading protocol](../shading-floor/README.md) separately tests what the grid implies for normal and roughness errors.

## One cell that defeats a 24-bit table

With grid denominator 16,777,215, cell 36,504 contains all heats strictly above 36,503/16,777,215 through 36,504/16,777,215 inclusive. Under the −3 °C forecast, [direct replay](test_witness.py) of the two endpoints gives different material symbols at 1,670, 4,140 and 6,410 seconds. The earlier endpoint has the same trace as inputs just inside the cell because no cut falls exactly on a grid point.

There is no available reconstruction strictly between the endpoints. Any grid point at or below the earlier endpoint misses at least those three observations at the upper end. Any point at or above the upper endpoint misses at least those three just inside the lower end. Moving farther away cannot undo a symbol change in this monotone model. Even an unlimited number of records cannot cure this particular failure without changing the grid or the rules.

## Additional checks after scoring

The three distinct blocked cells were replayed at 90-digit precision. For each feasible design the [storage check](storage_check.py) writes all internal upper endpoints, then all reconstructed heats as unsigned little-endian words. A separate reader recovers the records and checks the first and last grid cells assigned to each. The last endpoint is implicit. For the 32-bit radius-two design we also compare the recovered representative with both ends of every block under all three forecasts. Endpoint checks suffice because the symbols are monotone and there are no exact grid coincidences.

Run `python grid-cover/evaluate_grid.py` to regenerate the [report](Results.md), `python grid-cover/check_grid.py` to verify its tables and `python grid-cover/test_witness.py` for the additional direct checks. All widths refer to unsigned integer grids, including the endpoints 0 and 1. The input before selection is an exact real number. A floating-point implementation would need its own rounding analysis.

## Elementary cells

Let M be a positive integer. A table can store each endpoint and reconstruction as q/M with 0 ≤ q ≤ M. Its first endpoint at or above the input selects the record. The encoder can never distinguish two inputs inside the same elementary cell. Cell 0 is {0}. Cell k, for k from 1 to M, is ((k−1)/M,k/M]. The special cell at zero lets a table use zero as the first endpoint without losing that record.

Number the distinct joint paths 0 through n in increasing order of heat. At a cut, the earlier path still applies. As heat increases, each forecast and timestamp changes along a monotone chain of symbols and never returns to a symbol after leaving it. Within each forecast count changed timestamps, then take the maximum over forecasts. For any subinterval of path indices its endpoint distance is at most that of any containing interval.

## Why the greedy construction is optimal

For path i let R(i) be the last path within radius r to its right. R is nondecreasing by interval inclusion. Start at the first uncovered cell, whose earliest path is i. Of all grid points on paths at most R(i), take the rightmost as the reconstruction. Its path c could lie to the left of i because some paths contain no grid points. Check that R(c) ≥ i. If that fails, every grid point at or before c is too early and every attainable path after c is too late.

The selected reconstruction can serve every path from i to R(c). End the block at the rightmost grid point with path at most R(c). If it cannot even reach the upper endpoint of the starting cell, no other permitted reconstruction can cover that entire cell. Otherwise this block reaches at least as far as any feasible block covering that cell. Truncating the remaining blocks of any optimal solution at the new endpoint loses no coverage and needs no additional records. Repeating this argument proves minimality, or identifies the first impossible cell.

To implement the rightmost grid query for path j, take the integer floor of M times the cut from j to j+1, or M for the last path. A center on a cut sees the earlier path. The next cell begins strictly after its left endpoint and therefore uses the later path if the cut was exactly on that endpoint.

## Independent lower bound

Let L(i) be the first path within radius r to the left of i. A cell spanning paths a through b admits exactly the attainable center indices in [L(b), R(a)]. The attainable indices are the paths at the grid points. A cell with no such index certifies impossibility. Otherwise the endpoints of the allowed index sets are nondecreasing in cell order.

Select the first cell and then repeatedly select the first later cell whose smallest attainable center exceeds the preceding selection's right bound. Every pair of selected cells has disjoint allowed centers. Thus even assigning arbitrary collections of cells to a code cannot beat the number of selected cells. A feasible table with this many records certifies the exact minimum.

There is no need to visit all M+1 cells. A cut at x first changes the upper path of cell floor(Mx)+1 and the lower path of cell ceil(Mx)+1, when those indices are in range. Between events the two paths remain fixed. At most 2n+1 such runs suffice. This keeps even a 48-bit grid tractable without approximating its endpoints.

## Why arbitrarily fine grids can still cost records

If no reference cut is a grid point, both sides of every cut occur within one elementary cell. A record covering that cell must work for **both adjacent paths**. Thus every edge of the ordered path must be covered, even if approximate endpoints are arbitrarily accurate. This constraint can survive as grid spacing tends to zero.

Relax the grid to allow any center path but still require joint coverage of each edge. From path i at the start of the first uncovered edge, choose center R(i) and cover through j = R(R(i)). Any center covering path i can reach no further. The next uncovered edge starts at **j**, so start there again. If j = i while an edge remains, coverage is impossible. If there are no edges, one record suffices. The same interval exchange argument proves minimality for edge coverage. This count is a lower bound on any grid without exact coincidences.

If every path also contains a grid point, the bound is attained. Place each reconstruction anywhere on its center path. At each internal join, set the earlier block’s endpoint to a grid point on the shared path j. Because grid points avoid all cuts, the shared path occurs on both sides of the endpoint. The first and last records include the domain ends. A sufficient condition for every path to have a grid point is spacing smaller than the narrowest path interval.

For example, alternate changes to two timestamps at the five interior sixths of [0,1]. Require at most one mismatch. With grid denominator six, two records can cover paths 0–2 and 3–5. With denominator seven, the boundary at one half is unavailable. Each record can cover two edges at most, so five edges need three records. This example uses grid denominators directly, independent of any bit convention.

## Checks

Run `python grid-cover/test_construct.py`, `python grid-cover/test_precision.py` and `python grid-cover/test_edge_cover.py`. The controls enumerate subsets of possible reconstructed heats on small invented grids and test sub-grid displacements at four precisions. They test exact coincidences, repeated timestamps, simultaneous changes, unattainable centers and impossible cells. The computation assumes a constant set of forecasts, no second save and an exact real input. The distance concerns material symbols, without a perceptual interpretation.
