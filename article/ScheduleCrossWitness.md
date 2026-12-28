# Four shared schedules resolve the four open comparisons

[Plan](ScheduleCrossWitnessPlan.md) · [Choices and errors](schedule-cross-witness.txt) · [Search](schedule_cross_witness.py) · [Replay](test_schedule_cross_witness.py)

The [weighted lower bounds](ScheduleCrossFit.md) left four comparisons unresolved. For endpoint with schedule, history with both, and schedule with both, minimizing the reported weighted sum independently on each storm pair already improved both shading errors for both fits. For history with schedule, switching the choice on pair 24 (zero-based) sufficed. We replayed the two histories’ endpoint residuals for each method, using the same timing for both histories, both corrections and the coarse solver.

This resolves all six fit pairs on these records. Four admit a shared retrospective choice and two cannot. The four schedules differ. Pairwise feasibility alone cannot tell us whether history, schedule and both can share a single schedule.
