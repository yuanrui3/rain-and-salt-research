# Why the continuous starting values matter

The [protocol](CompatibilityPlan.md) starts from continuous early inputs. Even the complete four-code record for every pair can be insufficient. Suppose the two histories start at 10 and 10, then finish at 11 and 10 in byte units. No common offset can produce unequal target codes from equal inputs. Now move the first starting value to 10.25. Its code remains 10. Adding 0.25 to both starting values gives 10.5 and 10.25, which round to the required 11 and 10.

The [invented controls](test_compatibility_score.py) repeat this construction with 164 pairs per weight. Under the higher weight, 30 pairs have that one-code change, one changes by two codes in the first history, and 18 change by one code in both histories. The rest stay fixed. This gives 67 individual changes and total squared contrast drift 34. Moving only the 30 starting values changes the forward compatibility count from 0 to 30 out of 31 nonzero drifts. All bytes stay fixed. These are examples constructed from aggregate totals, independent of the pond replay.

## A second calculation

Write x,y for the starting inputs and i,j for the target codes. Set g = (i − j) − (x − y). When both codes are interior the exact test is −1 < g < 1. The reason is that each shifted input must land in a unit interval centered on its target, with the upper endpoint excluded. The lower endpoint for i must precede the upper endpoint for j, giving g < 1. The other ordering gives g > −1. The first constraint disappears if i = 0 or j = 217. The second disappears if j = 0 or i = 217. This covers clipping even when both histories saturate together.

The [contrast calculation](compatibility_check.py) checks the counts, energies, pair 30 and decision separately from the offset search. Both use the same replayed inputs. Agreement checks the feasibility calculation and reporting, without independently validating the physical model.

## What happened in the synthetic pond

In the [replay](CompatibilityResults.md) at the higher interaction weight, 32 of 34 pairs with nonzero contrast drift were compatible with one offset per pair. At the lower weight the count was 22 of 23. All 34 nonzero drifts at the higher weight had magnitude one code. Their squared magnitudes are positive integers summing to 34. This leaves room for larger changes within individual histories that cancel in the contrast.

The forward and reverse counts match in each row group. The identities can differ. At the higher weight, pair 30 fails forward and passes in reverse. At least one other pair must therefore change in the opposite direction. Reversing the test changes which continuous inputs are available and which two codes must be reproduced.

This test allows an unrestricted common offset per pair, unlike the one-code limit in the calibration exercise. A feasible offset need not match either simulated change. The result concerns information lost in storage before coverage. It cannot establish that shared shifts caused the rendered drift.

A [three-way comparison](ResidualOrder.md) of the two starting residuals preserves the answer for all future target codes, even when the archive discards the continuous values. This assumes the two inputs can be compared before storage.
