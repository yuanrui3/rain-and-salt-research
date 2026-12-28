# No single storm explains the increase in thickness error

[Plan](CommitDeletionPlan.md) · [All bounds and witnesses](commit-deletion.txt) · [Calculation](commit_deletion.py) · [Independent checks](test_commit_deletion.py)

On the [fixed eight-step grid](CommitEdges.md), retaining an additional learned result raised mean thickness response error in every one of 1,024 comparisons. **Removing any 11 of the 56 storm pairs still leaves every increase positive.** Removing 12 selected pairs can reverse one comparison. The counts agree for ten-second and two-second numerical references.

We remove entire pairs from scoring with the fitted model and all predictions held fixed. The error is the absolute discrepancy in wet-first minus dry-first thickness. A positive change favors keeping the physical proposal at the step in question. All other choices stay the same. The measurement uses the final state, so later inputs can change.

| Scored group | Single deletions tested per reference | First reversal at | Minimum change one deletion earlier (µm) | Reversing change (µm) |
|---|---:|---:|---:|---:|
| 64 minutes | 32,768 | 4 | +0.138704 | −0.195011 |
| 128 minutes | 24,576 | 5 | +0.430399 | −0.027164 |
| Pooled | 57,344 | 12 | +0.007441 | −0.104185 |

The table uses the ten-second reference. For the pooled two-second comparison, the smallest change after eleven deletions was +0.002585 µm. The first negative change was −0.109151 µm. These small margins concern numerical scores only. No visibility threshold follows.

For each step change, subtract the two absolute errors on each storm pair. To minimize the remaining mean with a fixed deletion budget, remove the largest differences first. Then minimize across step changes. The independent check retains the smallest contributions instead, tests every single deletion directly and verifies witnesses against both original predictions.

For the pooled reversal, start with only the first learned result retained and add the seventh. The witness indices are zero-based within the 56 pairs. The same subset is removed from both methods and both weather orders. The calculation allows any remaining duration mix. This is an adverse selection test on the known training set. It does not test refitting, new weather or whether a single player's experience improves.
