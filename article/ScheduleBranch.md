# One omission changes feasibility in 20 of 164 cases

[Plan](ScheduleBranchPlan.md) · [Search counts](schedule-branch.txt) · [Search](schedule_branch.py) · [Independent interval check](test_schedule_branch.py)

The six remaining omissions all exclude a shared winning schedule for history, schedule and both. These were pairs 25, 47, 71, 94, 112 and 129. Each leaves 65 or 66 timing-sensitive decisions. At a partial assignment, we pruned only when some subset of channels could not improve enough on average, even choosing its own best timing at each remaining pair.

To verify coverage, encode the choices as bits. A fixed prefix defines a contiguous integer interval. We rebuilt each pruning inequality from the recorded errors, sorted the intervals and checked that they cover the entire binary range exactly once. No case hit the limit of 200,000 nodes.

Combining the [original bound](ScheduleStability.md), [first search](ScheduleReversal.md) and [second search](ScheduleResolve.md) gives **20 feasible deletions and 144 exclusions**. The full sample excludes a win. This difference concerns reweighting inspected synthetic records without refitting. It has no sampling-probability or perceptual interpretation.
