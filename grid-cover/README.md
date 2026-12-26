# Design the table on its storage grid

The [rounding study](../finite-save/Plan.md) fixes the blocks before rounding. Here the available endpoints and reconstructed heats constrain the design from the start. We want to distinguish three possible failures. The storage grid may be too coarse for even one interval. The minimum number of records may exceed the available budget. Or a usable design may exist even when rounding another design loses its guarantee.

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
