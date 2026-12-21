# How many bits of frost preserve a signed change at a fixed patch?

## Frozen question

A [pond material](../materials/ice.py) draws normals and roughness at 16 registered coordinates from one frost byte and separate coverage. Can we store **six bits or fewer** for that byte while guaranteeing that any wet-first minus dry-first response changes by at most 1/255 in each output measure? The guarantee will use an endpoint budget of half that amount. Endpoint failure alone does not prove that the signed error exceeds the target.

Publish before optimizing or computing material distances. No new fits, storm histories, engine captures or evaluation groups. The [fixed-frame check](../normal-geometry/test_frame.py) previously exercised the interface, including all byte values. The neural mapping is already known. This study tests a numerical guarantee for that specific mapping. The thresholds are error budgets, with no claim of perceptual calibration.

## Frozen inputs and decisions

Use [shelter/check.py](../shelter/check.py) with its 16 sites, phase 100 and frozen neural model. Input indices 0 through 217 inclusive cover the range of the pond packing rule for rime fraction in [0,1], since 0.85 × 255 rounds to 217. Use every index even if some are absent in the storms. Input i means i/255. Repeat separately on the analytic reference as a sensitivity check, optimizing each code independently. Compare each output only with its own uncompressed version.

A code partitions the integers into consecutive nonempty bins. Each decodes to one integer in its bin. The same reconstruction applies to all sites, masks, schedules and histories. Preserve coverage exactly. For each input and reconstruction take the larger of the maximum absolute roughness difference and maximum Euclidean distance between unit normals over sites and coverage in [0,1]. The normal distance is a chord. There is no averaging. The [coverage calculation](Coverage.md) reduces the maximum to full coverage.

Use endpoint budgets of 1/510 (primary), 1/255 and 2/255. Find the smallest possible bin count for each, including all failed comparisons. Report the corresponding fixed width, maximum realized error in each channel with a witness input, reconstruction and site, and a code listing. A count at most 64 passes the primary sufficient test for the neural model. The analytic check and larger tolerances cannot rescue a failure.

The uncompressed control reconstructs every input exactly. For each width 5, 6, 7 and 8, also divide the 218 values into K = min(218, 2^width) equal-count bins with boundaries floor(218 j/K) for j from 0 to K. Use the lower middle integer in each. Report worst errors and thresholds met. Compare to the same uniform construction at the minimum count as well.

## Optimization and checks

For each possible reconstruction, find the longest contiguous acceptable interval containing it. A bin is legal if that interval covers the bin and the reconstruction lies inside. Minimize bin count by dynamic programming on prefixes. Resolve ties by smallest final-bin start, then smallest reconstruction, recursively. Independently enumerate possible bins by checking all integers from the proposed start through end against all in-bin representatives, then compute the minimum on suffixes. Compare costs and validate every chosen bin. Test small invented matrices against exhaustive partitions, including nonmonotone acceptability and a singleton-only case. Never assume that a closer byte has a smaller error.

Compare the ordinary material evaluation against a separate reconstruction of features, outputs and distances. Require absolute agreement within 10⁻¹² and identical feasibility masks. Treat equality as feasible. Withhold a numerical decision if any distance lies within 10⁻¹² of a threshold or if a check fails. Test coverage at 0, 1/4, 1/2, 3/4 and 1 against the full-coverage bound, including clear sites. Check each signed response by the triangle inequality. For four-term schedule interactions the safe bound is four times the endpoint budget.

## Accounting

For N independently encoded patch readings using one shared code, count a one-byte bin count plus one inclusive upper byte and one representative byte per bin. Charge ceil(N × width / 8) bytes for tightly packed indices. Report the first N at which the total is strictly below N bytes, or never. Assume N and the material are already known and exclude the unchanged mask. Uniform codes can use an agreed rule without a table. This is a storage comparison for cached readings. It cannot replace the physical state needed for later updates and does not measure a change in game size or frame time.
