# Would perfect schedule agreement repair the material error?

No, if the repair keeps the midpoint fixed. In **all 64 combinations** of random features and training partitions, both fitted models had larger midpoint errors than the coarse solver’s full errors in both roughness and shading normals. The same held in the original comparison. A correction would need to move the predicted contrasts themselves to close that gap. We [bounded that movement](Movement.md) and [tested unequal mixtures](Blend.md) of the scheduled contrasts.

We measure how much wet-first and dry-first histories differ at each of 16 registered sites on each of 164 synthetic storm pairs. We compare the neural material at eight-bit frost against an analytic material driven by a ten-second replay. The two schedules place an intermediate update at different times. All sites, including those with zero coverage, stay in the score. A midpoint here is an average of predicted **contrasts**, with no assumption that a renderer can realize it by changing a single normal.

## A reversal in the original fit

The higher interaction weight moved the midpoint of the normal contrasts closer to the target. Yet its full error rose. The last two contributions together more than offset the improvement in the midpoint. Roughness error fell under both measures.

| Channel | Weight | Full error | Midpoint | Excess separation | Vector remainder |
|---|---|---:|---:|---:|---:|
| Roughness | Lower | 429.189 | 421.036 | 8.153 | 0.000 |
| Roughness | Higher | 413.816 | 401.709 | 12.107 | 0.000 |
| Normal | Lower | 87.737 | 85.157 | 1.171 | 1.409 |
| Normal | Higher | 88.236 | 84.439 | 1.815 | 1.982 |

All entries are multiplied by one million and rounded separately. The coarse solver scored 306.104 for roughness and 76.157 for normals. Normal error uses Euclidean distances between contrasts, not angles.

## Where the vector remainder comes from

At one site let x and y be the early and late prediction errors of the contrast. Define E = (‖x‖ + ‖y‖)/2, M = ‖x+y‖/2 and H = ‖x−y‖/2. We calculate each term before averaging sites and storms.

    E = M + max(H−M, 0) + [E−max(M,H)]

The triangle inequality makes the bracket nonnegative. For [scalar errors](Midpoint.md) it is always zero. For vectors, the parallelogram identity gives M² + H² = (‖x‖² + ‖y‖²)/2 ≥ E². Thus max(M,H) ≥ E/√2. The remainder can reach (1−1/√2)E when x and y have equal length and are perpendicular. Two unit errors at right angles give E = 1 and M = H = 1/√2. Applying the scalar formula to that example would understate the error.

## How often did the ranking change?

Of the 64 additional combinations, increasing the weight reduced full roughness error in 23 and midpoint roughness error in 24. The two rankings disagreed in three. For normals the counts were 30 and 31, with nine disagreements. No full or midpoint comparison tied. These comparisons reuse the [same training pairs](FeatureDraw.md) and establish neither independent replication nor perceptual visibility.

The [plan](VectorGapPlan.md) preceded the decomposition. Run `python -B vector_gap.py` to reproduce the [scores](vector-gap.txt) and `python -B test_vector_gap.py` to check their summaries independently. The full errors include both the state prediction and the material approximation.
