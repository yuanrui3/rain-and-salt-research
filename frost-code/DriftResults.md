# A small error in one response can reverse a drift comparison

**The original comparison survived.** With both eight and seven bits, the higher training weight increased drift in roughness and shading normals. But when we used 32 other assignments of the same storms to training folds, rounding down by one frost index changed at least one ranking in 16 assignments. The error in every individual signed response stayed within the [earlier guarantee](SignedResults.md).

## What changed in the original comparison?

We used 164 synthetic storm pairs. Each had two weather orders and two schedules for the same final interval. At every fixed site we subtracted dry-first from wet-first. Drift measures the RMS change of that response between schedules. A positive gap means that the higher training weight gave more drift. The table multiplies the scores by 1,000,000. Normal differences use three-dimensional chord vectors.

| Channel | Frost bits | Lower weight | Higher weight | Gap |
|---|---:|---:|---:|---:|
| Roughness | 8 | 660.494 | 769.804 | +109.310 |
| Roughness | 7 | 1343.582 | 1429.110 | +85.528 |
| Normal | 8 | 101.932 | 120.338 | +18.405 |
| Normal | 7 | 203.668 | 219.199 | +15.531 |

Both rankings survived even though the drift scores themselves changed substantially. For example, roughness drift for the lower weight more than doubled. We applied the code only at the material input. The physical state and coverage used for each reading stayed fixed.

## What happened on the other folds?

Each cell counts assignments, with the original eight-bit direction on the left and the seven-bit direction across the top. An increase means more drift at the higher training weight. The original assignment is excluded.

| Channel and eight-bit direction | Decrease | Tie | Increase |
|---|---:|---:|---:|
| Roughness, decrease | 5 | 0 | 9 |
| Roughness, tie | 0 | 0 | 0 |
| Roughness, increase | 5 | 0 | 13 |
| Normal, decrease | 5 | 0 | 9 |
| Normal, tie | 0 | 0 | 0 |
| Normal, increase | 4 | 0 | 14 |

Both rankings changed in 11 assignments, one changed in 5 and neither changed in 16. We compared each assignment with itself at the two precisions. These overlapping assignments reuse all 164 pairs. The counts cannot estimate a probability of reversal on new storms.

## Why the error guarantee did not settle the ranking

If a single signed response has error at most e, comparing two schedules can cost 2e. Taking an RMS cannot increase that absolute error bound. Comparing two such scores can cost 4e. Across the original and alternative assignments, **none of the 66 eight-bit gaps** exceeded the [required margin](DriftPlan.md). The bound alone was inconclusive even when the ranking survived.

The [protocol](DriftPlan.md) preceded this replay. The [complete rows](drift.txt) report both weights, both precisions, the higher-minus-lower gap, the largest observed signed error and the margin check. H means increase, L decrease and T a tie within 10⁻⁹. Every eight-bit score matched the [archive](../fold-choice/scores.txt) within 10⁻¹². Two independent evaluation paths compared the byte streams, all material outputs and both orders of subtraction. The [archive audit](audit_drift.py) checks the counts and rejects altered records.

Run `python frost-code/drift.py`, `python frost-code/audit_drift.py` and `python frost-code/test_drift_report.py` from the repository root. This experiment concerns one synthetic material and a particular pair of fits. It measures neither visual quality nor the effect of using the compressed code to update physical state.
