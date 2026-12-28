# When can all three fits win?

[Plan](ScheduleReversalPlan.md) · [Schedules](schedule-reversal.txt) · [Search](schedule_reversal.py) · [Replay](test_schedule_reversal.py)

The original exclusion for history, schedule and both failed after 26 single deletions. Searching from existing schedules and equal-weight channel minima gave **15 wins and 11 unresolved cases**. The other 138 deletions retained the original exclusion. Both fold deletions losing that argument admitted a win, leaving two wins and two exclusions across folds.

For example, remove pair 146, using zero-based indices. Choose the lower average normal error gap on each retained pair. Even the weakest of the six improvements exceeded 0.12 millionths. This is an actual reversal of feasibility on fixed predictions. We used the reference errors to choose times.

The [bounded search](ScheduleResolve.md) follows only the 11 open cases.
