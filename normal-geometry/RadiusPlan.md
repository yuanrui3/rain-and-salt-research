# What is the smallest worst-case number of changed observations?

Exact [ten-second replay](EffectiveTraceResults.md) exceeds the 45,247 liquid records for both raw and grouped traces. Ask how many of the 721 observations must be allowed to differ, even when the observation offset is chosen after saving. Keep the entire initial heat domain, fixed synthetic cooling and frozen canonical mapping. Freeze before computing distances, packing sizes or selected centers on the study sequences.

## Objective and scope

For each representation separately, the Hamming distance counts timestamps whose pair or symbol differs, including both endpoints. A simultaneous mismatch of both bytes counts once. A record predicts one entire sequence. The encoder may know the forecast. Minimize the largest distance over all initial heats, with at most 45,247 possible decoded sequences. Report a constructive upper bound using actually reachable sequences and a lower bound allowing arbitrary sequence predictions. Claim the optimum only when they coincide. The primary question is whether one changed timestamp suffices for grouped traces. Report raw traces as a second case. This is a forecast-specific codebook size, excluding search, shared tables and indexing costs. An error at one observation may be large.

## Ordered path

Reuse the two sequences of timestamp sets at the [certified boundaries](CadencePlan.md), removing empty changes separately per representation. Each coordinate is monotone, so the distance between two ordered records is the number of distinct timestamp indices changed anywhere between them. A coordinate cannot revert. All intervening distances to the endpoints are therefore no larger.

For radius r start at the leftmost uncovered trace. Choose the rightmost reachable center within r of it. Cover through the last trace within r of that center and repeat. Every trace in the block is covered. The construction is optimal among reachable centers because no center covering the leftmost trace can reach farther right. Separately select the first trace, then repeatedly the first later trace at distance strictly greater than 2r from the last selected one. Every two selected traces are farther apart than 2r by monotonicity, so any radius-r codebook must have at least that many entries by the triangle inequality. If that packing fits but the reachable-center cover fails, retain an unresolved gap for arbitrary predictions.

Test r = 0, 1, 2 in both representations. The known counts guarantee radius two suffices for reachable centers if at most one timestamp changes per boundary. Check that condition and report exceptions. Report number of traces, both counts at each radius, the best interval for the optimal radius and the first feasible reachable radius. Preserve all gaps.

## Independent checks

Recover timestamp sets with both prior methods and compare every change. Recompute the rightmost feasible endpoints independently by a sliding window with per-timestamp multiplicities. Verify the minimum reachable-center count by backwards dynamic programming over all feasible centers for each left edge. Verify each packing gap by direct set union and check the previous trace could not have been selected earlier. Test on invented paths including repeated timestamps, simultaneous updates and exact radius ties. Stop on disagreement. No decoder training, hardware claims or interpretation as a perceptual threshold.

Run `python normal-geometry/test_radius.py` and `python normal-geometry/test_radius_audit.py` for the basic constructions and exhaustive small examples. If the reachable cover fits at a tested radius, the first such radius supplies the upper endpoint. If none fits, report the tested lower bound and lack of a feasible tested cover.
