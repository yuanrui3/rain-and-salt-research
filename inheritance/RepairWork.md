# How many updates does a finer replay require?

Even at 25 times the all-coarse step count, none of the 15 refinements fit the budget. The cheapest change used ten-second steps during the skip alone. It required 154,480 active steps versus 4,880 and slightly increased mean error. This finding applies to the [fixed choices](RepairWorkPlan.md) tested here. It leaves open what smaller or selective refinements could achieve. A [selective half-hour rule](FrozenSkip.md) fit within twice the baseline count but changed shading even while preserving thickness.

We reused the [hourly comparison](EventRepair.md) with the ten-second reference. P is the initial preparation, W the wet event, D the dry event and S the final interval. Both histories use the same event choice, even though W and D exchange positions.

## Two ways of counting

For each of 164 synthetic storm pairs, run each weather order and schedule separately without reusing intermediate states. Count strictly positive numerical updates for active work. For padded work, group the 164 histories of each order and schedule in one batch. At each interval, charge all 164 lanes until the longest duration finishes. Neither count includes the reference solution, computing the physical rates, moving data or rendering.

| Refined events | Active steps | Padded steps | Mean contrast error (µm) |
|---|---:|---:|---:|
| None | 4,880 | 7,216 | 14.750530 |
| P | 309,368 | 572,032 | 11.666278 |
| W | 313,756 | 572,032 | 14.637691 |
| PW | 618,244 | 1,136,848 | 11.827596 |
| D | 306,284 | 572,032 | 11.552323 |
| PD | 610,772 | 1,136,848 | 11.570965 |
| WD | 615,160 | 1,136,848 | 3.090706 |
| PWD | 919,648 | 1,701,664 | 0.320352 |
| S | 154,480 | 226,320 | 14.798402 |
| PS | 458,968 | 791,136 | 11.951652 |
| WS | 463,356 | 791,136 | 14.599001 |
| PWS | 767,844 | 1,355,952 | 11.844188 |
| DS | 455,884 | 791,136 | 11.600185 |
| PDS | 760,372 | 1,355,952 | 11.820320 |
| WDS | 764,760 | 1,355,952 | 2.873101 |
| PWDS | 1,069,248 | 1,920,768 | 0.000000 |

Under either count, six choices remain after excluding every option with a more accurate alternative at the same or lower cost, or an equally accurate alternative at lower cost. In order of increasing work these are None, D, WD, WDS, PWD and PWDS. The all-coarse choice was the only feasible option under the 2×, 5×, 10× and 25× budgets. We fixed the budgets after seeing the original errors but before calculating the step counts.

The [calculation](repair_work.py) rounds each positive interval length up to a whole number of steps. The [independent check](test_repair_work.py) follows the two event orders and schedules separately, subtracts successive step limits from each lane and compares all attainable budgets. Both use the same synthetic solver results. These counts are not measurements of elapsed time or energy.
