# What does dropping the third normal byte cost?

The [three-channel results](NormalCellsResults.md) did not save space. This retrospective test isolates the cost of removing one channel from B. Freeze the protocol and invented tests before evaluating the new representation on the fitted grid. The budgets refer to dense, uncompressed direction codes. No claim about GPU block compression, streaming, perceptibility or the whole game follows.

Reuse every input and both independent shader evaluations from the [normal protocol](NormalCellsPlan.md). Check all original normals have nonnegative z and length within 10⁻¹² of one. Stop and report ineligibility if any fail. Reproduce the original A and B results. Use their existing tolerances, exact rounding and angular checks. Use all 16 sites and all 256 inputs per decoder, with no masks or fitting.

## Two-byte representation C

Store B's signed x and y codes only. For integer codes i and j put s = i² + j². Decode the normalized vector (i,j,√max(0,127²−s)). This projects any point outside the disk radially onto its rim. Count strict overshoots and exact rim hits separately. Compare this direction to a polar reconstruction with azimuth atan2(j,i) and inclination asin(min(1,√s/127)), using the north pole at s=0. Require component agreement within 10⁻¹². Group by the stored pair before projection. Enumerate all unordered pairs and independently check against grouped counts. For every site C cannot have more groups, fewer shared pairs or a smaller maximum hidden angle than B, allowing 10⁻¹¹ radians for the last comparison. This follows by forgetting z. It does not bound reconstruction error.

## Decision

At a site allow C at most 0.1 milliradian more maximum reconstruction error than B and at most 0.1 milliradian more maximum hidden angle than B. This numerical stress budget is about 1.3% of a signed component step near the pole. It is not a visibility threshold. Require both conditions at 15 or more neural sites. Compare unrounded values with inclusive limits of 0.0001 radians. Report separate and joint passes, plus the strict secondary comparison with 10⁻¹⁰ radians on both increases, for each decoder. Keep the analytic control separate. Report per-site signed changes C minus B in both maxima, distinct codes and shared pairs, and minimum original z. Include zero input and verify its error is zero to 10⁻¹¹ radians. Print angles in milliradians to six decimal places. Report 512 versus 768 raw bytes per site for the same 256 directions, excluding roughness and decoder costs.

Run `python contact/test_two_channel.py` for invented controls. Include the pole, rim, overshoot, zero and negative-z rejection, and two nearly horizontal rays with the same transverse codes but distinct stored z. Preserve any misses. No additional grid or choice of budget after inspection.
