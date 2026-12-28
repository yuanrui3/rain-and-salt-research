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

## Can choosing the schedule rescue a fitted correction?

**For thickness, even a separate choice on every storm pair cannot do it.** Give a fitted method its better timing on every pair and the uncorrected solver its worse timing. The fitted method still has higher mean thickness error. This holds for each of the six fixed fits. It follows from the [published means and drifts](../penalties/weather.txt) without knowing which storms benefited from an early update.

| Loss in mm | Upper bound for coarse | Lower bound for every fit |
|---|---:|---:|
| Endpoint thickness, ten-second reference | 0.000386 | 0.001982 |
| Thickness contrast, ten-second reference | 0.000526 | 0.000795 |
| Thickness contrast, two-second reference | 0.000528 | 0.000797 |

For one method let M be its equally weighted mean error across both schedules. Choosing one schedule on each pair changes M by at most half the mean absolute difference between the two errors. By the reverse triangle inequality, the difference in absolute errors on a pair cannot exceed the absolute change in the prediction when the reference stays fixed. The mean absolute change cannot exceed the root mean square change D. Thus every selection has mean error in **[M − D/2, M + D/2]**. The same bounds hold for randomized choices. The two histories in each contrast share the same timing.

For a contrast, D is the reported thickness contrast drift. Switching the common reference changes M but cancels out of D. For endpoint thickness, average over both histories as well as pairs. The [decomposition](../penalties/study.py) gives D/2 = √(S² + I²), using the schedule and interaction columns of the ice row. The [check](test_solver_bounds.py) tests the identities on all 625 four-cell residual arrays with entries from −2 to 2. It expands printed means and drifts by half a unit in their last decimal and rounds table bounds outward. The limits are conservative. We did not run an adaptive policy.

**What about shading?** The drift intervals overlap for roughness and normal contrast. This argument cannot establish their ordering under unrestricted storm-dependent timing. For probabilities fixed across storms, the smallest fitted error across twelve combinations of fit and timing exceeds the largest coarse error in every one of the ten columns. Both the aligned 60-second replay and the continuous solution also beat the coarse solver in each column. We did not measure their computational cost.

**All ten mean errors stay lower for the coarse solver when the early probability is between 43% and 57% on every pair.** To see this, write the early probability as ½ + u. If |u| ≤ 0.07, the argument above bounds the change in mean loss by 0.07D instead of D/2. For the material outputs, apply the same inequality to Euclidean errors, averaging over sites before taking the final bound. Every fitted shading error remains above the corresponding coarse error. For example, on the normal contrast of the schedule fit the mean gap is 0.00000792926 and 0.07 times its drift is less than 0.00000731. The coarse normal contrast stays fixed.

For heat, rime and the small-contrast subset we only need nonnegative errors. Let A sum the two schedule means of a fit and B those of the coarse solver. The expected fitted error is at least 0.43A and the expected coarse error is at most 0.57B. The former exceeds the latter in all three columns for each fit.

The ten columns comprise five endpoint errors, three contrast errors, a second thickness contrast reference and a thickness contrast on 120 pairs with absolute reference contrast at most 0.02 mm. Each comparison uses its own units and population. The three table bounds use all 164 pairs. Changing fits across storms or combining predictions before scoring falls outside this argument. A mean advantage need not hold on every pair.

Run `python -B article/schedule.py` and `python -B article/test_schedule.py`, then verify the tables with `python -B article/test_schedule_text.py` from the repository root.

[What if the update time depends on the storm?](ScheduleOracle.md)
