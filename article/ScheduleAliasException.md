# How many exceptions to one timing are necessary?

[Plan](ScheduleAliasExceptionPlan.md) · [Pairs and gaps](schedule-alias-exception.txt) · [Calculation](schedule_alias_exception.py) · [Independent checks](test_schedule_alias_exception.py)

The [full-byte lookup](ScheduleAliasSupport.md) separated every sensitive pair. If all pairs start with one default timing, how many individual decisions must change to improve both roughness and normal contrast error over the coarse solver?

| Fit | Early default | Late default |
| --- | ---: | ---: |
| endpoint | 10 | 10 |
| history | 10 | 15 |
| schedule | 8 | 7 |
| both | 13 | 13 |
| main | impossible | impossible |
| scaled | impossible | impossible |

The schedule fit needed seven exceptions to a late default. Switching pairs 11, 30, 50, 84, 114, 130 and 138 to early achieved the joint win. Six switches could not improve normal error enough. Indices start at zero. For the higher interaction penalty (both), either default needed thirteen exceptions.

For each channel, rank pairs by the decrease in the error gap when switching. The sum of the k largest positive gains is the most a budget of up to k switches can help. The larger of the two required counts therefore bounds the joint requirement from below. For each finite entry a single list of exactly that length met both strict thresholds. We verified the counts by dynamic programming and the listed decisions by subtracting the two histories’ endpoint residuals.

These are counts of retrospective exceptions, with no byte accounting or evidence of transfer. An exception changes the choice on both histories for both methods. The [fault analysis](ScheduleFault.md) asks the reverse question of how many adversarial changes can defeat an existing win.

[Can the same choices work for different fits?](ScheduleCrossTriple.md)
