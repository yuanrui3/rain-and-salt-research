# Would updating the mask reveal the six changes?

No. In the [coarse solver comparison](PreviewBlend.md), recomputing coverage at each reading still left zero pairs with a detectable numerical change at the specified threshold. Removing the mask entirely exposed five pairs at all five times. This last control forces the material onto sites regardless of ice coverage.

We kept the simulated states fixed and used unrounded frost. At 120 seconds after the common weather block, the learned update gave the following results.

| Coverage input | Branches with different coverage between schedules | Pairs with a light change | RMS change |
|---|---:|---:|---:|
| Original reference | 0 | 98 | 0.000116002 |
| Reference continued to the reading | 0 | 100 | 0.000115994 |
| Each prediction at the reading | 23 | 103 | 0.000115946 |
| Fully open | 0 | 113 | 0.000115855 |

The first two rows use the same mask for early and late commits. The third lets predicted coverage and frost vary together. More pairs crossed the threshold even though RMS fell slightly. The threshold of 10⁻¹⁰ tests numerical change only.

The [plan](GateReplayPlan.md) fixes the four comparisons. The [code](pond_gate_replay.py) checks independent coverage arithmetic and a second lamp evaluation at 120 seconds. The [report](gate-replay.txt) lists all five times. These are observation choices on the same 164 synthetic pairs.
