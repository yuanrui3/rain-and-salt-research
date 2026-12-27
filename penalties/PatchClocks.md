# A timing mismatch can make a compressed restart appear more accurate

With the ten-second solver, shifting one clock by half a minute made the decoded depth disagree with the reference on **178 fewer pairs on average** than a copy of the original depth. At equal observation times, the copy always agreed and the decoded depth disagreed on an average of **4,494 pairs**. The score reversal came from comparing different instants. It gives no evidence that compression improved the simulation.

| Solver | Clock pairing | Identical depths | Decoded depth | Difference |
|---|---|---:|---:|---:|
| Continuous | Matched | 0 | 5,315.97 | +5,315.97 |
| Continuous | Reflected | 98,461.07 | 98,661.83 | +200.77 |
| Continuous | Half-minute | 98,461.07 | 98,552.77 | +91.70 |
| Continuous | Independent | 65,622.28 | 65,933.87 | +311.58 |
| Ten-second | Matched | 0 | 4,494.00 | +4,494.00 |
| Ten-second | Reflected | 98,395.33 | 98,217.33 | −178.00 |
| Ten-second | Half-minute | 98,395.33 | 98,217.33 | −178.00 |
| Ten-second | Independent | 63,775.67 | 64,347.33 | +571.67 |

Each entry averages the count of depth/event pairs with at least one different freeze flag over the specified schedule pairs. We kept 11,017 depths and 26 thaw rows, with both clocks individually uniform over offsets 0 through 59 seconds. Reflected offsets sum to 59. A half-minute shift wraps modulo 60. The cold control always agreed.

The [earlier clock test](PatchOffset.md) sampled both paths at the same time. Here we compare the same minute index, even when the paths use different offsets. We used minutes 0 through 183 so that every offset has 184 observations. Dropping the endpoint made no difference to any of the matched counts.

Among the 60 cyclic shifts, the smallest mean difference occurred at four seconds for continuous replay (−1,404.97) and ten seconds for stepped replay (−1,542.67). Both maxima occurred at zero shift. These are sensitivity bounds within the cyclic family. A [uniform marginal comparison](PatchCoupling.md) extends the bounds to random couplings. Averaging all cyclic shifts recovers independent pairing because each ordered pair of offsets occurs once.

The [independent calculation](test_patch_clocks.py) counts equal runs of frozen samples from melt times, checks the complete matrices against depth interval intersections and verifies selected trajectories with the solver. The design follows the [paired schedule comparison](../schedule-pairs/Plan.md). The offsets do not represent measured player behaviour.

[Plan](PatchClocksPlan.md) · [Calculation](patch_clocks.py) · [Results](patch-clocks.txt)

Rows give weather, solver step, pairing, identical-depth mean, decoded mean and difference. Cyclic rows give the first minimizing shift and difference followed by the first maximizing shift and difference.
