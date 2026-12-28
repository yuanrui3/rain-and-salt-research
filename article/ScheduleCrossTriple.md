# Four fits can win alone, at most two can win together

[Plan](ScheduleCrossTriplePlan.md) · [Result](schedule-cross-triple.txt) · [Search](schedule_cross_triple.py) · [Independent certificate](test_schedule_cross_triple.py)

On these 164 synthetic storm pairs, a schedule chooses early or late for each pair. Every method being compared uses that choice for both histories. A win requires lower mean errors than the coarse solver in both roughness and shading-normal contrasts by more than a billionth. We hold coverage at its reference value.

| Fits sharing one schedule | Result |
| --- | --- |
| endpoint and history | excluded |
| endpoint and schedule | feasible |
| endpoint and both | excluded |
| history and schedule | feasible |
| history and both | feasible |
| schedule and both | feasible |
| history, schedule and both | excluded |

Here “both” names a fit. Every pair in the last triple [can win together](ScheduleCrossWitness.md), but the schedules differ. No single schedule works for all three. Every other triple contains an [excluded pair](ScheduleCrossFit.md).

## A check using only normals

For each storm pair and timing, average the three fits’ normal contrast errors and subtract the coarse error at that timing. Take the smaller of the two gaps for each storm pair. The mean of those minima is **+0.167546 millionths**. Even the best schedule for that average leaves at least one fit worse than coarse on normals. Random timing shared by the methods cannot improve this bound in expectation.

None of the three pair schedules won unchanged on the triple. The exclusion follows from the positive bound, independently of the unsuccessful local search. We checked it by reconstructing endpoint residuals and adding the resulting binary64 errors as exact fractions.

These are small differences on inspected synthetic records. They show why allowing each fit to choose its own timing can change a comparison. They do not establish a visible difference or a policy for new storms.

[What happens if one pair is omitted?](ScheduleStability.md)
