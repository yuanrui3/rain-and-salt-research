# Can a balanced lamp schedule change the winner?

Yes for packed drift, even against the coarse solver. No for response error in this test. Each of four lamp orders was used for exactly 41 of 164 inspected storm pairs. Each pair got the same order for both methods being compared. We changed only which pairs got which orders.

The table gives the higher weight correction (both) minus each control. A negative entry favors both. The middle column scores every storm equally under all four orders. The bounds allow assignment after seeing the losses. They do not estimate how often a random assignment would reverse a comparison.

| Packed squared drift × 10⁹ | Minimum | Uniform | Maximum |
|---|---:|---:|---:|
| main | -83.159 | 30.864 | 145.294 |
| scaled | -63.975 | 49.447 | 163.199 |
| coarse | -45.829 | 209.065 | 464.620 |

The entries are differences of mean squares. Taking the square root of each arm separately preserves rank. Each bound can use a different assignment.

For packed absolute error, even the smallest gaps were positive at 5.109, 3.697 and 41.978 millionths of linear light against main, scaled and coarse. Raw frost had positive gaps throughout for both metrics. The [complete report](balanced-sweep.txt) covers all twelve comparisons. These are the same four single sweeps as in the [timing study](CrossFittedClock.md). The simultaneous measurement and signed double sweep were excluded.

## How to check the bounds

For each pair and order, subtract the control loss from the loss of both. Each row must contribute one entry and each column must be used 41 times. Starting with a balanced assignment, exchange rows around a cycle of columns whenever this reduces total integer cost. Each improvement is strict and only finitely many assignments exist.

For an independent check, assign a price to each column. Subtract the prices and take the minimum in each row. Their sum plus 41 times the sum of prices is a lower bound on any balanced assignment. The [solver](sweep_assignment.py) requires this bound to equal the cost of its feasible assignment exactly. Repeat with negated costs to certify the upper end. Small examples also use exhaustive enumeration.

Rounding each paired loss difference changes an extremal mean by at most half a cost unit relative to the computed inputs. That is 5 × 10⁻¹⁹ for absolute error and 5 × 10⁻²² for squared drift. The [plan](BalancedSweepPlan.md) keeps those bounds separate from floating point and model error.

**For an evaluation, record the assignment alongside the totals.** Equal counts alone can conceal a dependence on storm identity. The [pairing identity](SweepGeometry.md) concerns equal weighting within each pair, a stronger condition. All results reuse inspected synthetic pairs and a fixed material with a simultaneous reference.

[How often could an unfavorable assignment arise under a uniform shuffle?](SweepSpread.md)

[What if each fold is balanced?](SweepFolds.md) · [Why do some extremes survive every quota?](SweepSlack.md)
