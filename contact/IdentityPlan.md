# How much information comes from following the same sites?

This follow-up uses four previously studied synthetic phases and one fixed panel. The fixed-loss results with site labels are known. Freeze the comparisons below before inspecting anonymous readings. No fitting, panel search, additional surfaces or new holdouts.

Use the [panel transfer](PanelTransfer.md) setup. Six sites 0, 1, 4, 7, 11 and 13. Known phase 100 through 103. Depths 128 and 127, common past shift from −16 through 16, known subsequent walk of up to 16 steps in {−1, 0, 1}. The observation at each site is the signed difference of two eight-bit neural roughness codes. The two readings forming a difference are always paired correctly. Compare all six sites with the worst case over one known site absent for the entire path. The observer knows the remaining set in either case.

Compare three readouts with exactly the same scalar contrasts.

1. Labeled sites give site-indexed time series.
2. Tracks give the multiset of complete time series, with a common unknown permutation across visits.
3. Snapshots give the multiset of values at each visit separately, with unrestricted permutations between visits.

For each phase, loss condition and readout report the smallest number of distinguishable shifts over paths spanning two units and the smallest span guaranteeing all 33 on every path reaching that span. Search 0 through 16, retaining failure if none suffices. Span is highest minus lowest visited offset. Enumerate intervals containing zero with width plus distance to the nearer endpoint at most 16. Repeated offsets add no distinction under these rules. For the three span-two intervals include every single-site loss when testing the worst case. First confirm the labeled fixed-loss counts 33, 23, 27, 25 and guaranteed spans 2, 8, 5, 7. Stop on disagreement.

For phase 100 with no loss, report one collision removed by labels over tracks and one removed by tracks over snapshots if available at span two. Prefer the lowest left endpoint and then lexicographically first shift pair. Include an attainable walk and raw contrast vectors. Independently reconstruct the rounded tables, verify all partitions by matching equal responses with multiplicity and count reachable intervals via a walk recurrence. Check that forgetting information never splits an equivalence class. Failure of any check blocks interpretation.

These finite distinctions concern time series of correctly paired contrasts. They cannot tell whether a camera could match the two branches, whether a surface would stay visible, or how often tracking fails.
