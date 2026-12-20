# Does the known relation between the two inputs improve the bounds?

## Follow-up design

The [first test](ResponseResults.md) compared a neural estimate to the full channel range. Its separate observation about the roughness formula motivates this retrospective extension. We have already seen the weights, path estimates and sampled contrasts in [the original report](response.txt). Freeze the calculations below before evaluating the new bounds. This is a check of mathematical looseness on the same examples. No independent generalization or new material predictions.

Keep the same four input gaps, coordinates, phase, mask, functions and channels. Reuse the existing absolute and centered derivative bounds for the neural correction. Do not refit. Report both estimates separately. This extension focuses on neural outputs. The analytic function is unchanged.

## Product and clamp

Let h and l be the larger and smaller inputs, with 0 ≤ l ≤ h ≤ 1 and l ≥ (1−d)h. Set t=h−l. A single clamped correction c is bounded by A=1.5 in magnitude and has Lipschitz bound D. The original estimate used (A+D)d. Expand the product instead.

    |h c(h) − l c(l)| ≤ A t + (1−t) min(2A, D t).

For 0 ≤ t ≤ d ≤ 1/2 the right side increases until the clamp transition, then decreases. Before saturation its derivative is A+D(1−2t). Afterwards its slope is −A. For each normal coordinate use the value at min(d,2A/D), using d for D=0. This permits the two coordinates to peak at different t. Report that relaxation explicitly.

For roughness add 0.42 t to 0.16 times the right side. This increases even beyond saturation because 0.42−0.16 A is positive. Use the value at d. Compare to the stronger benchmark 0.48+0.18 d derived after the first study. A tie counts as uninformative.

## From slopes to unit normals

Multiply the Euclidean length of the two component bounds by 0.14 to get a slope distance limit s. Cap s by 2R, where R²=2(0.21)². Compare two steps separately. The first bounds the chord by min(s,2R/sqrt(1+R²)). The second uses

    chord ≤ 2 s / sqrt(4+s²).

To see the second bound, draw the line through the two unnormalized normals in the plane z=1. Its perpendicular distance p to the origin is at least 1. Place the endpoints along that line. Their angle at the origin is the integral of p/(p²+x²) over the segment, measuring x from the nearest point on the line. This even, decreasing-in-distance integrand has the largest integral on a centered segment. The angle is at most 2 arctan(s/(2p)), which gives the displayed chord bound. The zero-distance case is immediate. Opposite slopes of length s/2 attain the bound for s ≤ 2R in the enclosing disk. This need not be possible at a single material coordinate.

## Checks and decisions

Use exact rationals for all squared bounds and decisions. Publish the design first. For every d and each path estimate report the original capped bound, the product bound, the final geometric bound for normals and the existing sampled lower check. Show how many roughness bounds strictly beat the stronger benchmark and how many normal bounds strictly beat the original chord ceiling. Separate changes caused by the product and by geometry. Count ties and compare to original capped bounds. Never interpret a smaller limit as a change in the rendered output.

Reconstruct derivative limits by the original independent path contractions. Check the product maximum against direct corner choices for two independently clamped correction values under their distance constraint, including D=0 and exact saturation. Validate the geometric step on rational slope pairs, including opposite, identical, orthogonal and same-direction vectors. Include a control where the old nonexpansive estimate is loose. Stop interpretation on any failed identity, increased limit or sampled distance exceeding its bound by more than 10⁻¹². No new probes, held-out sites or images.
