# Does uncertainty in exposure change the preferred prediction?

In this [planned example](GainBoundsPlan.md), the answer at a 1% tolerance depends on whether the camera settings were locked across histories within each schedule. With that lock, the prediction that repeats the nominal images wins throughout the allowed range. With four independently uncertain exposures either prediction can win. Both methods face exactly the same reference in each comparison.

## Why the grouping matters

Write the change in the difference between histories as (A2 − B2) − (A1 − B1). Both schedules observe A = (1, 2) and B = (2, 1) before calibration. The first predictor repeats these values. The second adds (0.1, 0) to A2. Their predicted changes are zero and (0.1, 0).

Let t be the reference change after multiplying each image by a gain between 1 − e and 1 + e. The second squared error minus the first is

    ||(0.1, 0) − t||² − ||t||² = 0.01 − 0.2 t₁.

The squared reference term cancels because the reference is shared. Only the first site enters the difference. Its four coefficients in order A1, B1, A2, B2 are −1, 2, 1, −2. Sum coefficients within each group before choosing the gain. Setting each gain to its upper or lower endpoint according to the resulting sign maximizes a linear function. Reversing the choices minimizes it. Interpolation covers the entire interval.

One common gain or one per history therefore leaves the difference at 0.01 for every budget. Gains shared within schedule give coefficients 1 and −1. Four separate gains give a sum of absolute coefficients of 6. The ranges are 0.01 ± 0.4e and 0.01 ± 1.2e respectively. The first ties occur at e = 1/40 and 1/120. Strict reversal requires a larger budget.

## Exact bounds

All entries below are multiplied by 10,000. The last two columns deliberately let the two predictors use different reference corners. They give extrema over that finite control only. The linear argument does not extend to each squared loss in isolation.

| Budget | Within schedule | Four gains | Within schedule, unpaired | Four gains, unpaired |
|---|---:|---:|---:|---:|
| 0% | 100 to 100 | 100 to 100 | 100 to 100 | 100 to 100 |
| 1% | 60 to 140 | −20 to 220 | 60 to 148 | −32 to 292 |
| 2% | 20 to 180 | −140 to 340 | 20 to 212 | −268 to 628 |
| 5% | −100 to 300 | −500 to 700 | −100 to 500 | −1700 to 2500 |
| 10% | −300 to 500 | −1100 to 1300 | −700 to 1300 | −7100 to 8500 |

For one gain or one per history, even the unpaired control stays at 100 in these units. At 10% with four gains, separating the references expands the possible loss difference from a width of 0.24 to 1.56. It changes neither winner at zero uncertainty nor which budgets permit a reversal on this grid.

The [formula](gain_bounds.py) and [direct corner enumeration](test_gain_bounds.py) use exact arithmetic. The calculation concerns uncertainty in an external reference. [Fitting predictions to the answers](RegisteredAppearance.md) is a different operation. Record which captures actually share a calibration before interpreting the ranking. These budgets do not estimate camera accuracy.

On the [synthetic exposure grid](../acquisition/WindowGain.md), a shared gain preserved all 11 strict interaction rankings at 1% uncertainty. Independent gains per reference image allowed either ranking for each of the 11 at 0.1%.
