# Just record the solver schedule

For the seven positions 2, 3, 4, 22, 32, 41 and 61, storing which of the three schedules was used suffices. The decoder needs neither the time index nor the exact gain in this test.

We checked the 1,562 timed pairs of opposite weather orders that could otherwise match with unlogged gain. Requiring equal schedule left **zero**. Requiring equal observation time left **302**. The earlier three-label assignment also left zero, but using schedule alone avoids consulting the clock.

The [plan](RankSchedulePlan.md), [calculation](rank_schedule.py) and [counts](rank-schedule.txt) compare two exact feasibility tests on the same synthetic candidates. The [triangle](RankExtra.md) proves that a third label is necessary for these readings. The schedule field supplies exactly three. This assumes the schedule is recorded correctly and uses the same definitions as the simulated bank. It does not guarantee recovery with unmodeled schedules, intermediate times, nonlinear image processing or gain outside the tested interval.

[Does the schedule itself reveal the weather order?](RankObserver.md)
