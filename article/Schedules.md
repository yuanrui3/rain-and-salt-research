# The update schedule can change which correction looks more accurate

In the [pond comparison](../penalties/README.md), each history ran with the intermediate update early and late. We originally averaged each error equally across schedules. The higher interaction weight lost three of four response comparisons against the lower weight. Give the early schedule 93% of the weight and it wins all four. **It still fails the original decision rule and loses all four comparisons to the uncorrected solver.**

[Retrospective design](SchedulePlan.md) · [Archived scores](../penalties/weather.txt) · [Exact thresholds](schedule.txt) · [Calculation](schedule.py) · [Independent checks](test_schedule.py)

## How much would the schedule mix have to change?

Let p be the chance that the intermediate update occurs eight minutes after the common block starts. Otherwise it occurs eight minutes before the block ends. Use the same selection for both weather histories and every method. Assume this choice is independent of the storm. We take the expectation of the error incurred under that choice. Averaging two predicted states before shading would be a different experiment.

Each cell gives the early share above which the higher weight improves the named response error by more than 10⁻⁹ in that measure’s units. The comparison is strict at the exact cutoff. The displayed percentages are rounded. We keep the original 164 pairs, reference coverage and eight-bit frost throughout.

| Error in the signed weather response | Against lower weight | Against scaled control | Against uncorrected solver |
|---|---:|---:|---:|
| Thickness, ten-second reference | 57.0367% | 48.3199% | Never |
| Thickness, two-second reference | 57.0367% | 48.3199% | Never |
| Roughness | Always | 18.2132% | Never |
| Normal vector | 92.5254% | 61.6781% | Never |
| All four together | 92.5254% | 61.6781% | Never |

Thickness uses two references for the same predictions. The four rows therefore give four criteria, not four independent replications. The scaled control changes the total loss weight relative to the ridge penalty. The two control columns isolate different comparisons.

**The normal vector sets the cutoff against both weighting controls.** Against the lower weight, its mean error fell by 0.00000008886 with the early update but rose by 0.00000108659 with the late update. With the original half-and-half mixture the late loss outweighed the early gain. If early updates were more common than 108759/117545 of the total, the gain would be large enough to clear the numerical margin.

The schedule mix leaves eight failures in place against each weighting control. Both material drifts rose. Under each schedule the endpoint errors of rime, roughness and the normal increased. No reweighting of response errors fixes those changes. Against the uncorrected solver every response comparison failed under both schedules, in addition to 13 failures on the other checks. Ice error counts did not worsen against any control.

## Exact calculation from printed means

Let a and b be the higher-weight error minus the control error under early and late updates. The expected difference is b + p(a − b). When a is less than b the acceptance region is

    p > (b + 10⁻⁹) / (b − a).

Reverse the inequality when a exceeds b. For equal slopes of the two error lines, compare the constant gap directly. Intersect each region with [0,1], then intersect across the four criteria. The [machine-readable report](schedule.txt) stores gaps in units of 10⁻¹¹, so the margin is 100 units. Square brackets include a boundary. Round brackets exclude it.

A printed early or late error can move by half of the last digit. A gap can move by a full digit. The least favourable perturbation for every comparison increases the higher-weight error and decreases both controls. The opposite perturbation helps every comparison at once. These extremes respect the shared higher-weight result. We use only the schedule-specific means, treating the printed averages as arithmetic checks. The resulting joint cutoff against the two weighting controls ranges from 92.5246% to 92.5263% under those perturbations. This is sensitivity to rounding, separate from uncertainty about future storms.

A second calculation tests each interval endpoint and the open pieces between endpoints. It also compares weighted errors directly at 1,001 probabilities for each of three rounding settings. The original equal-weight failures agree with the archived decision lists. No simulation, refitting or additional observations enter this calculation.

## Why the same 93% share can give a different answer

A player could pause more often in some weather. A constructed example shows what this changes. Divide 164 abstract pairs into two equally sized groups. Always take the early update in one group and take it 86% of the time in the other. The average is still 93%. Keep the four printed normal response means for the higher and lower weights, early and late.

Hold three errors constant across all pairs at their reported means. For the higher weight’s early error, put one group 0.0000002 above the mean and the other equally far below. If the group with more frequent early updates gets the larger error, the higher weight loses. Swap the two errors and it wins.

| Assignment of the higher weight’s early error | Expected error difference × 10⁹, higher minus lower |
|---|---:|
| Same mean in both groups | −6.5785 |
| Larger where early updates are more frequent | +7.4215 |
| Smaller where early updates are more frequent | −20.5785 |

Both assignments preserve the four schedule-specific error means. They do not reconstruct the original joint predictions, drift scores or weather histories. This is an illustration of what those four means alone leave unresolved.

This analysis cannot identify the effect of a player who pauses preferentially during certain storms. That would require the joint distribution of the storm and the update time. The comparison gives no reason to change the game clock.

Run `python -B article/schedule.py` and `python -B article/test_schedule.py`, then verify the tables with `python -B article/test_schedule_text.py` from the repository root.
