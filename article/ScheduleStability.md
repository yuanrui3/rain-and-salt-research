# What survives removing one storm pair?

[Plan](ScheduleStabilityPlan.md) · [Statistics](schedule-stability.txt) · [Analysis](schedule_stability.py) · [Direct replay](test_schedule_stability.py)

The [timing table](ScheduleCrossTriple.md) gives exact answers for the full sample. Keep each winning schedule or exclusion bound fixed and remove one observation at a time. All seven arguments still worked together after **111 of 164** single removals and **none of four** whole-fold removals.

| Fits | Fixed argument | Single removals losing it | Fold removals retaining it |
| --- | --- | ---: | ---: |
| endpoint, history | bound | 18 | 2 |
| endpoint, schedule | witness | 11 | 1 |
| endpoint, both | bound | 1 | 3 |
| history, schedule | witness | 24 | 1 |
| history, both | witness | 18 | 2 |
| schedule, both | witness | 10 | 3 |
| history, schedule, both | bound | 26 | 2 |

For a witness we tracked the largest remaining mean gap, which must be below −1e−9. For an exclusion we tracked the mean of the per-pair weighted minima, which must be at least −1e−9. A failed argument leaves feasibility open. The [follow-up search](ScheduleReversal.md) asks whether the answer actually changes for the triple. Training and predictions stayed fixed throughout.
