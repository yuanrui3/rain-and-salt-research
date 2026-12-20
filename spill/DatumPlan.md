# Can the timing effect survive uncertain terrain heights?

## Question and comparison fixed before scoring

In the [original passage test](GateResults.md), moving the time a passage opens changed the final bank marks in 5 of 360 paired histories. That test counted equality with a crest as contact. The stage, bank heights and crests were all integers. Even a very small vertical error could break a tie. Which differences survive every admissible terrain, and how often can the timing of an edit matter on **one shared terrain**?

This is a retrospective sensitivity analysis of a prescribed-level graph model. Freeze and publish this design before evaluating any perturbed map on the histories. Keep the [original design](GatePlan.md), including the 360 event sequences, source, diagonals, 16 sites, spill classification and six reset-or-halve updates. Compare always open against opening just before tick 4. Keep the same final geometry within each pair. No material fitting or new storm data.

## A shared map, with unknown heights

Add a fixed offset to each vertex height, including the source, and to each of the seven wall-edge crests. Use the same offset on the moving passage in both positions, so opening always lowers that crest by exactly 2. All other edge crests remain zero. Each of the 23 offsets can vary independently in [−ε,ε], with 0 < ε < 1. This is a worst-case test in the original arbitrary units. The experiment assumes no survey calibration or probability distribution over sites.

Hold all offsets fixed across both branches, every tick and every history. Keep the water levels and storage ledger unchanged. Positive depth everywhere along a path is a separate diagnostic, implemented by strict comparison with the original heights at every vertex and wall crossing. It still cannot measure flow or the width of a channel.

At an integer stage, a nominal height h blocks below h and passes above h regardless of offset. At h itself only the sign matters. Each nonpositive offset therefore has effective integer threshold h and each positive offset has threshold h+1. Both choices are attainable simultaneously for any assignment of the signs. With the passage sign shared, all 2²³ assignments cover the full box exactly for the prescribed events. The all-low assignment must recover the original tie convention. All-high must match strict contact on the unperturbed map. Ordinary edges at level zero do not break this identity because all vertices are then above the water.

## Primary test

For a fixed map, count histories with a nonzero final moisture difference at any site. Report the smallest and largest count over maps. For each extremum supply an attaining map and replay its count. Break ties by the smallest unsigned mask, using one for positive and zero for nonpositive. Assign bits from least significant upward to the vertices in lexicographic (x,y) order, then to wall edges sorted lexicographically by their ordered pair of endpoints, each edge oriented left to right.

Separately count histories with a difference on **every** map, on **some but not all** maps and on **no** map. Partition all 5,760 history–site pairs the same way. Report the all-low and all-high counts, the set overlap of histories in those two controls and the same summaries for positive and zero spill. Optimize each stratum separately and do not add its extrema to infer a pooled extremum.

A strictly positive minimum means that for every map at least one history requires edit timing or equivalent information to recover both final profiles. A positive count in the every-map class establishes a stronger claim about identifiable histories. Zero in either test prevents its respective claim. The two decisions need not agree. All assignments reuse the same histories.

## Computation and independent checks

1. At each stage enumerate only the bits at a tied height. Condition first on the shared passage bit. Use triangle adjacency and graph search to recover both open and closed reachable sets. Group equal pairs of sets at each stage, preserving multiplicity and the smallest mask. Combine levels within a passage sign only. Check that raw multiplicities sum to 2²³ and wet sets are nested as stage rises. Opening can never reduce reachability.
2. Each site now has an effective first reachable level under each geometry. For each possible ordered pair of levels, tabulate a bit set of histories for which direct reset and decay leave different values. Combine the 16 sets by union for the map count. Use union and intersection across maps for possible and guaranteed differences. Keep exact zeros.
3. Reconstruct the graph independently from coordinate offsets. Check every assignment of tied bits at each level using a disjoint-set traversal. Verify the map counts independently using backward last-wet times and the maximum stage after the edit. Any site reached at least once from tick 4 onward must tie. Replay the minimizing and maximizing assignments on the full uncompressed graphs. Require agreement on the controls, both kinds of counts, witnesses and strata before interpretation.
4. Include invented controls where a shared map forces some history to differ but no individual history differs on every map, where the all-high and all-low counts agree despite different histories, and where assigning two unrelated signs to one moving crest creates an impossible pair of thresholds. Reject independent map choices per tick, branch or history.

The [invented control](test_datum.py) uses just one crest and two isolated pulses at tick 3, with heights 1 and 3 respectively. With a fall from 3 to 1, only the first pulse separates the branches. With a fall from 4 to 2, only the second does. Both maps therefore yield one difference and the intersection is empty. Using a different offset on each side of the edit could give spurious counts of zero or two. Run `python spill/test_datum.py` to check this example and the backward scan on invented levels.

This study isolates geometric threshold sensitivity in a prescribed wetting model. A timing difference in moisture alone cannot establish a visible image difference, a need for a particular storage format, or transfer to a freely evolving water surface.
