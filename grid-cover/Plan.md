# Minimum record counts with representable endpoints and centers

Freeze before computing any pond results for this design. Use the same synthetic three-forecast study as the [rounding protocol](../finite-save/Plan.md), with canonical material symbols, right-closed intervals, the entire continuous heat domain, zero initial rime and a common reconstructed heat. Reuse the certified joint path and its 243,032 classes. Here both columns are constrained during optimization. This separate study does not alter the fixed-table comparison.

## Primary question

At radius two, can the 45,247 liquid records support the worst-case guarantee with a common p-bit grid for both block endpoints and reconstructed heat? Test p in 16, 24, 32 and 48 with M = 2^p−1. Report all four. For each precision distinguish an impossible cell from an exact minimum above budget and a feasible design within budget. Report the smallest tested precision that fits and the smallest packed table that fits, with ties favoring smaller p. Exclude code, alignment, query time and solver arithmetic. Do not infer monotonicity in p because these grids need not be nested.

## Controls and checks

Repeat for radius one. At radius one any feasible count must be at least 51,574 and at radius two at least 27,217 from the unrestricted common-heat result. If any grid allows a smaller count, stop for investigation. Compare radius two to rounding the published greedy table only after both studies are verified. No optimizing against shading outputs, and no claim of optimality for normal or roughness error.

Certify each floor and ceiling from rational enclosures. Reject overlap with a grid point unless equality is proved. Use the [greedy construction](README.md) with the forward distinct-time reach. Check each block at its extreme paths against compatibility windows reconstructed from independent sliding counts. Certify the minimum by a matching lower bound from cells with disjoint center sets. In case of failure report the first impossible cell index, its extreme path indices and their allowed-center intersection, with adjacent attainable indices or absence. Do not report the number of prefix records as a minimum for an impossible instance. Check the complete reachable table has strictly increasing endpoints through M. Charge ceil((2N−1)p/8) bytes for N records, including any singleton at zero. Preserve negative results. Stop on disagreement.

## Endpoint coincidence control

Compute the minimum edge-cover count for each radius as described in the [proof](README.md). Report how many joint cuts coincide exactly with grid points and how many joint path classes have no attainable grid point. Whenever no cuts coincide, require any feasible grid count to be at least the edge-cover count. Require equality and a feasible solution if every path is attainable as well and the edge cover exists. An impossible edge cover disallows all grids with zero coincidences. Compare the edge-cover count with the unrestricted minimum to separate the cost of avoiding cuts from any additional grid coarseness. A stronger general statement requires a certified positive lower bound on the minimum separation, including domain endpoints. Report the first integer p for which 1/(2^p−1) is strictly below that certified lower bound. This sufficient precision applies only to grids without exact coincidences.

Run `python grid-cover/test_edge_cover.py`, `python grid-cover/test_construct.py` and `python grid-cover/test_precision.py` before any pond scoring. This is a retrospective synthetic study. No new training, engine captures or real-world measurements enter the comparison.
