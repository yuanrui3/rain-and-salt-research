# When one scored pair changes the comparison

In **20 of 64** combinations of random features and training partitions, leaving out a single storm pair could reverse the drift ranking for at least one eight-bit shading channel. Thickness never reversed. We kept all predictions fixed. The change comes entirely from which pairs receive weight in the final score.

The [feature sweep](FeatureDraw.md) compares two weights on the interaction between weather order and update timing. For each combination we removed each of 164 synthetic wet-first and dry-first pairs in turn. We then recalculated the difference in RMS drift between the higher and lower weights. The [plan](FeatureOmitPlan.md) was written after seeing the full scores and before these omissions. Each comparison uses the same remaining 163 pairs in both arms.

| Drift | Combinations admitting a reversal out of 64 | Reversing omissions out of 10,496 | Distinct pair indices out of 164 |
|---|---:|---:|---:|
| Thickness | 0 | 0 | 0 |
| Eight-bit roughness | 16 | 98 | 57 |
| Eight-bit normal | 16 | 100 | 55 |
| Either eight-bit channel | 20 | 168 | 67 |
| Continuous roughness | 25 | 101 | 37 |
| Continuous normal | 20 | 72 | 32 |
| Either continuous channel | 29 | 147 | 43 |

The denominators answer different questions. In the eight-bit case, a reversal was possible in 20 combinations, but only 168 individual omissions produced one. For continuous frost, more combinations admitted a reversal even though fewer individual omissions produced one. The only tie occurred for the continuous normal with seed 18034, partition 1 and pair 58 removed. We counted that tie separately. When we [matched the omitted pair, draw and partition](PrecisionOmission.md), only 12 of 303 influential omissions reversed a ranking at both precisions.

## Does the original trade-off survive?

With all pairs present, 32 combinations reduced thickness drift while increasing both eight-bit material drifts. Of those, 24 kept that pattern under every single omission and eight lost it under some omissions. Among the other 32, ten acquired it under some omissions and 22 never did.

A storm that changes a score need not be anomalous. All counts reuse the same weather and the omissions overlap. They give no frequency for new storms. Removing a training example and fitting again is a [different experiment](../deletion/Results.md).

## Checks

Run `python -B feature_omit.py` here and compare its output to the [pair indices and totals](feature-omit.txt). Each deletion was evaluated by subtracting one contribution from the total and independently averaging the retained contributions. The script checks every initial score against the feature sweep. Run `python -B test_feature_omit.py` to reconstruct the counts and joint patterns from the recorded indices.
