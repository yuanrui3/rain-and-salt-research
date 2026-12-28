# Can additional readings compensate for exposure uncertainty?

Keep one fixed record for **every** gain in a closed band around one. A single gain must apply to every reading and both explanations in a comparison. This is more restrictive than allowing different exposure settings for different histories. The [first failure](RankGain.md) could have been peculiar to one seven-byte selection. All 18 original selections failed by 100 parts per million.

| Maximum gain deviation, ppm | Original designs still sufficient | Minimum bytes | Number of minimum designs |
|---:|---:|---:|---:|
| 0 | 18 | 7 | 18 |
| 100 | 0 | 8 | 30 |
| 500 | 0 | 10 | 108 |
| 1,000 | 0 | Impossible | 0 |

Each position records one linear byte under a particular lamp at a fixed site. The records need to distinguish two weather orders across all 9,216 opposing candidate pairs. Each explanation can independently choose one of five observation times. Timing is simultaneous within each panel. We allow a further independent 1% error in each brightness before rounding. The same synthetic training surfaces, materials and physical update schedules recur throughout.

At 100 ppm the first optimum adds position 2 (site 0 under lamp 2) to the first seven-byte record. At 500 ppm the first minimum solution uses different positions. At a gain of approximately 1.00070979, AB candidate 47 at 15 seconds and BA candidate 42 at 225 seconds can agree at every position. Both use surface 7. Even supplying that surface identity would leave this pair unresolved. The [report](rank-budget.txt) lists the exact gain and all 64 shared codes. Knowing that the gain lies in a wider band can never rule out this example.

## What was optimized?

For each timed pair and gain, collect the positions at which the two attainable code intervals are disjoint. A fixed record must intersect every such set. An empty set rules out any successful selection. The [search](rank_budget.py) starts at the lower gain endpoint and records changes only after all simultaneous rounding events. When one endpoint changes, only pairs involving the affected candidate need to be updated. Discarding duplicate sets and strict supersets does not change which selections work.

The [independent calculation](rank_budget_check.py) intersects gain intervals for possible common codes. It checks the 18 old designs and the first proposed optimum for each feasible band. To reject smaller records, it suffices to reject them on a subset of gains. The [checks](rank-budget-check.txt) use exact positions within each band for this lower bound. The [plan](RankBudgetPlan.md) is retrospective. The byte totals exclude the shared decoder, registration and calibration. They are not a storage lower bound for arbitrary encoders.

The [complete curve](RankFrontier.md) locates the changes between these four choices.
