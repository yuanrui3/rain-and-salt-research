# One level of byte error defeats exact recovery

In the [clean patch test](PatchRead.md), one centre and three roughness readings identified every code. With independent errors of at most one level per byte, even all 16 centres and all four channels together left **683 ambiguous pairs** for the neural material and **680** for the analytic reference. The largest gap between compatible codes was four in both cases. These are counts among 23,653 unordered pairs of different frost codes. They need no assumed error probabilities.

| Output | Readings per centre | Neural pairs | Reference pairs | Largest gap, neural / reference | Minimum shared centres |
|---|---:|---:|---:|---:|---:|
| Roughness | 1 | 733 | 730 | 5 / 5 | 9 |
| Roughness | 3 | 683 | 680 | 4 / 4 | 7 |
| Normal | 1 | 7,915 | 7,837 | 56 / 55 | 4 |
| Normal | 3 | 7,603 | 7,526 | 54 / 53 | 4 |
| Joint | 1 | 733 | 730 | 5 / 5 | 9 |
| Joint | 3 | 683 | 680 | 4 / 4 | 7 |

The table uses the full patch for ambiguities. The last column asks how many centres preserve every distinction still possible on the patch, with material known. A smaller number can indicate lost information. For example, the current normal query fell from 16 required centres to four as the number of ambiguous pairs grew.

## Which loss matters?

With three joint readings, the first clean optimum (centre 0) leaves 835 pairs per material under error and a gap of five. Centre 2 alone matches the full patch's worst gap of four across the two materials. Seven centres are needed to match every pairwise distinction. The choice depends on what the decoder must guarantee.

For a known material, take the smallest and largest code consistent with the observation and round their midpoint to the nearest integer. Its worst absolute error is at most half the maximum gap rounded up. An observation shared by the widest pair forces at least this error for any integer estimate. Thus centre 2 already attains the best worst-case error of two code levels for this task. The estimate can lie outside the feasible set.

## Verification

Two codes can share an observation exactly when every corresponding output byte differs by at most twice the error allowance. Clipping does not invalidate the test because both centres of the intervals are valid bytes. The [independent check](test_patch_noise.py) intersects clipped intervals, constructs a common integer observation for each compatible full-patch pair and checks all 65,536 site subsets using sums over supersets. Ambiguity need not be transitive.

[Plan](PatchNoisePlan.md) · [Calculation](patch_noise.py) · [Results](patch-noise.txt)

Headings give channel, continuation radius and error allowance. Each shared row gives minimum size, number of optima, first optimal set, best single-centre gap and first attaining index. Material rows give pair count and gap for the full patch, then for the first shared clean optimum. The input code is uniform and the three readings use alternative continuations. Errors can vary independently across bytes, sites and queries. This bound has no empirical sensor calibration.
