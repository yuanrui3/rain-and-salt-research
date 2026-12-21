# Diminishing slopes preserved the eight-bit ordering

**The higher training weight produced more roughness drift for every increasing concave response with secant slopes between 0.18 and 0.66.** This held across 164 previously inspected synthetic storm pairs, and again with pair 30 omitted from scoring. It concerns the pooled score. Individual storms can behave differently.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/67e3c685189eb6830a2cdb3e777f6f2c317ab5e3/spill/ConcavityPlan.md) · [Scores and witnesses](concavity.txt) · [Single-bend comparison](HingeResults.md)

For each predictor we compared wet-first with dry-first roughness under two update schedules. Drift measures how far the signed weather-order effect moves when the update time changes. The quantity below is the difference in mean squared drift, higher training weight minus lower. A positive difference means a less stable response. It says nothing about which prediction is closer to real ice.

## A lower bound that one curve attains

At the observed frost levels every admissible law can be represented as a mixture of curves whose slope drops from 0.66 to 0.18 at a single knot. A knot at zero gives the constant slope 0.18. We included both endpoints. Each site can use its own curve, fixed across all storms, predictors, schedules and weather histories. We held the mask and the stored frost inputs fixed as the law changed.

Write K for the difference of the two matrices of mean products of signed drifts, with one column per knot. The score for weights w is the sum of Kᵢⱼ wᵢ wⱼ. The weights are nonnegative and sum to one, so the smallest entry L bounds the score from below. The minimum U over mixtures of at most two knot curves bounds it from above.

| Pairs | Path | Knots | Entry bound L | Edge minimum U | Test | Decision |
|---:|---:|---:|---:|---:|---|---|
| 164 | 0 | 124 | 2.51938e-08 | 2.51938e-08 | entries | positive |
| 164 | 1 | 124 | 2.51938e-08 | 2.51938e-08 | entries | positive |
| 163 | 0 | 123 | 2.53483e-08 | 2.53483e-08 | entries | positive |
| 163 | 1 | 123 | 2.53483e-08 | 2.53483e-08 | entries | positive |

Both arithmetic paths agreed. The two bounds coincide **exactly** on each path. The minimum occurs at the zero knot, among others. At this witness the lower and higher weights gave RMS drift of 260.42 and 304.98 millionths of a roughness unit on all pairs, and 250.10 and 296.47 millionths with pair 30 omitted. These RMS values describe a minimizer of the difference in mean squares. The difference of RMS values is a different objective.

Every cross term was positive, including those between distant knots. This is stronger than checking the curves in isolation. In a [separate example with five invented pairs](ThreeDrops.md), every blend of two knot curves gives a positive score but an equal mixture of three gives a negative one. There the same protocol correctly leaves the sign unresolved.

## Why the minimum is not unique

A [post hoc check](test_concavity_face.py) identified all minimizers at the sampled levels. The 25 ordered entries for byte codes 0 through 4 paired with one another equal L. Every other entry is strictly larger. Any mixture supported on those five knots attains L. Giving positive weight to a different knot puts positive mass on a strictly larger diagonal entry.

For each weather history the early and late schedules share a mask. Wherever the mask was nonzero and the stored frost changed between schedules, both codes were at least 4. For any of the first five bends the two readings therefore lie on the same final segment. Its constant offset cancels in the schedule difference. The curve can still change an individual reading.

## Limits and reproduction

This result covers eight-bit frost with reference coverage. Continuous frost admitted a reversal even with a single decrease in slope. Eight-bit frost also admitted a reversal when the slope could rise. The current comparison establishes neither a guarantee for arbitrary neural materials nor a visible difference in rendered images. It uses no new evaluation groups.

Run `python spill/concavity_score.py` for the exact comparison, `python spill/concavity_table.py` for the table and `python spill/test_concavity_face.py` for the equality check. Path 0 reads the original pipeline and path 1 reconstructs the inputs independently. The score program checks every matrix entry by two constructions, evaluates the optimizing mixture directly in all four cells and replays each witness on the opposite path. Decisions use exact fractions before decimal formatting. The archive uses zero-based indices, byte codes for knots and the mass on the first listed knot. Both minima selected index pair (0,0) and mass zero by the tie rule. No diagonal scaling was needed.

The earlier single-bend study divided each mean squared difference by the square of the initial slope. Here the reported bounds are unscaled. The earlier minimum at a bend of zero used the same effective slope of 0.18. Multiplying its normalized value by 0.66² recovers the current minimum to the printed precision.
