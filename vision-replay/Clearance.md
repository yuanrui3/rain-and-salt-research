# A single uncertain transition can reverse the ranking

An illustrative candidate and comparator disagree about when an obstruction clears. Under the [prespecified three-clock check](ClearancePlan.md), shifting the possible clearance time from the first sample to just after it switches the candidate from **worse by 1/2** to **better by 1/2** in false persistence rate. The observations and predictions never change. This tests sensitivity to the reference time only.

## Both methods see one event

At 1, 2 and 3 seconds the candidate gives obstruction probabilities (3/4, 1/4, 1/4) and the comparator (1/4, 1/4, 3/4). Declare positive at 1/2 or higher. The last independently obstructed time is 0.25 s and first definitely clear time is 1.25 s. Assume a single transition C and continuous valid observation through 3.25 s. At C the glass is clear.

| Clearance | Samples in [C,C+2s) | Candidate minus comparator positive rate | Difference in Brier loss over all three samples |
|---|---|---:|---:|
| (0.25 s, 1 s] | 1, 2 | +1/2 | 0 |
| (1 s, 1.25 s] | 2, 3 | −1/2 | −1/3 |

When all three observations are clear, the squared losses are permutations of one another. When only the first is obstructed, changing its binary label lowers the candidate's loss relative to the comparator by one in the sum, or one third on average. The one-nanosecond check is an endpoint convention test. It is not a statement of camera accuracy.

For an integer timestamp t, the label changes at C = t + 1 ns. The recovery interval admits it at C = t − 2 s + 1 ns and loses it at C = t + 1 ns. Partition the admissible integer times at those points and evaluate each constant piece. This gives all attainable paired differences without assuming a distribution over transition time. Identical methods give exactly zero in every piece even if their individual rates change. Subtracting separate marginal extrema could suggest a gap that was never possible.

An additional constructed control used four scheduled samples, candidate (0,1,1,0) and comparator zero. Across (0,3 s] the three paired rates are 1/2, 1 and 1/2. Checking just the two extreme event times would miss the largest difference.

[Exact implementation](clearance.py) and [checks](test_clearance.py). From this directory run `python3 -IB test_clearance.py`. The caller must establish complete scheduled support, a single transition and no recurrent obstruction. Missing predictions or an incomplete right boundary fail this test. Uncertain labels remain outside the primary endpoint. No empirical recovery rates were inferred.
