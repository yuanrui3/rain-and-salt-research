# How accurate must the reading be before a five-bit save?

The [two-change result](ChangesResults.md) uses five bits to **store** a code. The encoder sees an arrival reading before reducing it to five bits. Must that reading be much more precise? A threshold placed exactly on an observed value can make a tiny downward error change a label. Moving it into a gap can help. We test the best possible placement, including changes to the partition itself.

This is a retrospective sensitivity analysis of the same 512 synthetic training nights. Keep the data and the stability and separation definitions from the [threshold study](ChangesPlan.md). No new weather inputs, fitted predictor or calibration. Freeze the comparison before evaluating the margins.

## Requirements

One nondecreasing threshold table, shared by all nights and both solver resolutions, uses at most 31 cuts. Codes increase at equality. Every night must have distinct codes for the two weather orders at each step. At most two of the 1,024 individual histories may change code between steps. Additionally **every reading must retain its own nominal label** after any additive error in [−r,r] clipped to [0,1]. This includes both readings of the two exceptional histories. This last requirement is stronger than asking the two orders to remain distinguishable. It models exact restart labels, not visual similarity.

The primary decision asks whether this is possible at r = 2⁻¹⁷, half the spacing of a uniform grid with 16 fractional bits. Report the exact supremal radius for the same requirements, including whether equality works. Give the smallest integer b ≥ 0 such that r = 2^(-(b+1)) works. This is a worst-case perturbation guarantee. Actual rounding to a particular aligned grid could perform differently. All binary64 inputs are treated as exact rational numbers. No claim about physical sensor error or storage cost of the shared table.

## Which constraint sets the radius?

Use the same 31 cuts with no constraint on changes across steps. Also remove both limits, retaining separation and exact label protection. The no-limit result distinguishes a measurement bottleneck from restrictions on codes. Separately, compute the margin if the earlier [31-cut-budget witness](changes.txt) must retain its partition but each threshold can move freely within its gap. Report the earlier fixed-threshold radius as well. Do not optimize or retest a prediction model.

For the two capped searches archive one maximizing cut list as ranks among the sorted distinct readings. Prefer fewer changing histories, then fewer cuts, then smaller last cut working backwards. State the number of affected histories and cuts. Report the minimum number of changes at the boundary under the best 31-cut solution, or infeasible if no table separates. Do not count gains on a secondary comparison as a primary pass.

## Exact certificate

For adjacent occupied levels with boundary readings x < y, one cut t protects both labels if x+r < t ≤ y−r. Clipping gives no extra freedom here because a cut distinguishing the two is in (0,1]. Thus a cut is possible precisely when y−x > 2r. A midpoint attains every radius strictly below half this gap. At equality the two closed perturbation intervals intersect. This explains the strict decision, including at powers of two.

Sort the distinct adjacent gaps exactly. To test a candidate bottleneck g, merge across every gap smaller than g. Run the original minimum-change partition algorithm on the resulting ranks, without changing history identities. A table with minimum selected gap at least g exists exactly when that test succeeds. Search for the greatest feasible g. Repeat with all gaps equal to g also forbidden. Verify failure at that boundary. Without either limit, cutting every allowed gap is optimal for separation. For each within-step order pair take its largest intervening gap, then take the smallest of these maxima.

Independently, work directly with the original readings. For each successive cut charge the histories it changes for the first time. Exclude cut positions that violate the gap bound. Verify the minimum change count at the winning gap and at the closed boundary. For the unrestricted-change comparison also count required cuts greedily, placing the last allowed threshold before each deadline. Directly replay midpoint thresholds and the two extreme perturbations at the primary radius whenever feasible. Check equal gaps, repeated values, endpoint clipping, one-sided equality, and exhaustive subsets on constructed examples.

Run `python -B memory/test_margin.py` for constructed cases. Only after publication run `python -B memory/margin_score.py` on the training prefix.
