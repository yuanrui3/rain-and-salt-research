# What if the melt time may move?

[Plan](PatchSlackPlan.md) · [values](patch-slack.txt) · [calculation](patch_slack.py) · [independent checks](test_patch_slack.py)

Within 3 µm on the same synthetic grid, a common 12-bit index can preserve all minute flags yet still move a held melt by ten seconds. Ten seconds is the smallest achievable worst-case allowance across both solvers at this width. At 13 bits the requirement falls to 1.332 seconds and all capped held times can be exact. These are integer millisecond ceilings, with no claim about perceptual tolerance.

|Solver|Minute flags required|11 bits (ms)|12 bits (ms)|13 bits (ms)|
|---|---|---:|---:|---:|
|Continuous|No|3171|1470|1250|
|Continuous|Yes|infeasible|1470|1253|
|Held|No|10000|10000|0|
|Held|Yes|infeasible|10000|0|
|Joint|No|10000|10000|1332|
|Joint|Yes|infeasible|10000|1332|

Crossings increase monotonically with initial depth. For each depth and offset one through three, take the largest absolute change across all requested crossings. At a fixed tolerance each admissible set is an interval with nondecreasing ends. The rightmost representative covering the leftmost uncovered depth reaches at least as far as any alternative covering that depth. Repeating gives the minimum count. Binary search finds the first feasible tolerance. A scalar heat calculation checks counts from the opposite end, including one millisecond below each positive optimum. At 1,332 ms with exact minute flags the joint cover needs 8,130 entries, versus 8,294 at 1,331 ms.

Both times are capped at 11,040 s. Exactly 218 held event-depth combinations first melt on the endpoint, versus zero continuous ones. Capping equates those melts to later ones, so zero capped error alone can change the final flag. Requiring exact minutes restores that distinction. A held solver can jump an entire step even between nearby depths. The joint 12-bit assignment with minute flags maps 1.600 to 1.603 mm, shifting event 0 by one step.

Rows after the endpoint counts give solver, minute constraint, bits, tolerance, minimum count, count one millisecond below, source and representative indices (add 1600 for µm), solver within the subset (continuous first for joint), thaw event and realized ms. Indices are zero-based. Infeasible rows give the count without a timing restriction. Zero-error rows use a placeholder pair. Bit widths exclude dictionary storage. For a separate check on what the guard does to shading, see the [directional response test](PatchLight.md).
