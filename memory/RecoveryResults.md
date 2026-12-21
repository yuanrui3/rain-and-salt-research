# Separating rounding losses from table losses

The fixed table merged 21 weather-order pairs across both solver steps. The adapted table merged 16, exactly those already indistinguishable after rounding. The [joint test](RecoveryPlan.md) **passed**. It required at most 31 cuts and a reduction greater than 1e−12 in all six lower bounds.

The adapted table uses 26 cuts, 27 levels and 5 bits per label. Storing the positive cut positions minus one takes 416 bits with a known count. Every reading first goes through the same zero-offset grid with 16 fractional bits, including the endpoint 1.

## What is left of the error bound?

| Step | Collision source | Pairs | Frost | Roughness | Normal change |
|---|---|---:|---:|---:|---:|
| 2 s | Already on grid | 7 | 2.53680878e-05 | 1.38669481e-05 | 1.1901999e-06 |
| 2 s | Added by fixed table | 4 | 0.00176797858 | 0.000816701497 | 8.78626084e-05 |
| 2 s | Fixed total | 11 | 0.00179334667 | 0.000830568445 | 8.90528083e-05 |
| 10 s | Already on grid | 9 | 0.000961887435 | 0.000438948557 | 5.22528733e-05 |
| 10 s | Added by fixed table | 1 | 3.66329262e-05 | 2.02055344e-05 | 1.89537204e-06 |
| 10 s | Fixed total | 10 | 0.000998520361 | 0.000459154092 | 5.41482453e-05 |

For each of 512 synthetic training nights we compare the change from parking to idling with automatic defrost under opposite weather orders. If those orders have the same code, one prediction must cover both. The [triangle inequality](README.md) charges half the difference between the two responses on a collision, with zero contribution elsewhere. We divide by all 512 nights. Surface columns also average 64 analytic material sites per night. The first row of each step is the bound for both the grid and the adapted table.

## Replay stability

Out of 1,024 individual histories, 484 changed grid reading when the solver step changed from two to ten seconds. The numbers changing label were 8 for the fixed table and 28 for the adapted table. The adapted table minimizes cuts for this particular separation task. It does not minimize label changes.

The [archive](recovery.txt) lists the integer cut positions before subtracting one. A disjoint interval check verified the minimum count. An independent evaluator checked the surface terms. We reproduced the earlier floor-bin controls separately. Choosing thresholds used both replays of the training readings and no future responses. Lower bounds alone cannot establish accuracy for a learned predictor or a new storm.

Run `python -B memory/recovery_score.py` and `python -B memory/test_recovery_report.py`.
