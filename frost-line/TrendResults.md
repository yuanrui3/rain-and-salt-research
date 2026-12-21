# Knowing whether the temperature rose allowed gentler fits in all six records

At the common allowance, separating recent warming from other visits reduced the steepest required response in all six laboratory frost records. Only the two mars_hot files beat every rotation of that flag. In each mars_cold file, one rotation did better. A flag can ease the fit simply by separating difficult pairs of readings.

The [earlier temperature lookup](OrderResults.md) had only eight observations at repeated means. A table can memorize distinct temperatures by changing very quickly between them. Here we ask how steep a response the reported intervals require. A larger number means a greater change in at least one reflectance band per degree Celsius. Infinity means no single-valued response can meet the intervals at a repeated temperature.

The flag records whether the current mean temperature exceeds the previous one. A tie counts as no rise. The first reading initializes the comparison, leaving 340 scored visits from six files. We allow different curves for the two flag values. This enlarges the set of possible fits, so an improvement alone says little about whether the timing of the flag matters.

## Primary allowance

For each band and visit the interval radius is the larger of the reported spread and 0.02. The three middle counts compare all nonzero circular shifts of the flag with its original timing. A smaller slope limit is better. A unique win requires a strictly lower limit than the temperature-only table and every shifted control. Decisions use exact fractions before display rounding.

| File | No rise / rise | Temperature | With flag | Shifts below / equal / above | Strict drop | Uniquely best |
|---|---|---:|---:|---|---|---|
| CR_16.txt | 5 / 46 | 0.00861994 | 0.00421235 | 0 / 3 / 47 | yes | no |
| CR_5.txt | 5 / 46 | 0.0124526 | 0.00429028 | 0 / 4 / 46 | yes | no |
| mars_cold_16.txt | 7 / 55 | 0.807409 | 0.00636577 | 1 / 0 / 60 | yes | no |
| mars_cold_5.txt | 8 / 54 | 1.06582 | 0.00656861 | 1 / 0 / 60 | yes | no |
| mars_hot_16.txt | 8 / 49 | 1.05855 | 0.00857078 | 0 / 0 / 56 | yes | yes |
| mars_hot_5.txt | 9 / 48 | ∞ | 0.00832569 | 0 / 0 / 56 | yes | yes |

## Earlier file-specific floors

Replace 0.02 with each file's [first feasible floor](FloorResults.md). These floors were selected for the earlier shared-line problem. The present test lets each band vary separately and removes the first visit from scoring.

| File | No rise / rise | Temperature | With flag | Shifts below / equal / above | Strict drop | Uniquely best |
|---|---|---:|---:|---|---|---|
| CR_16.txt | 5 / 46 | 0.0282904 | 0.00426732 | 0 / 1 / 49 | yes | no |
| CR_5.txt | 5 / 46 | 0.0915739 | 0.00440184 | 0 / 2 / 48 | yes | no |
| mars_cold_16.txt | 7 / 55 | 0.905494 | 0.00870896 | 0 / 1 / 60 | yes | no |
| mars_cold_5.txt | 8 / 54 | 1.23902 | 0.00881962 | 0 / 2 / 59 | yes | no |
| mars_hot_16.txt | 8 / 49 | ∞ | ∞ | 8 / 48 / 0 | no | no |
| mars_hot_5.txt | 9 / 48 | ∞ | 0.00838536 | 0 / 0 / 56 | yes | yes |

At these file-specific allowances five limits fell. In mars_hot_16 even the flag left incompatible readings at the same temperature, while eight shifted versions removed that obstruction. Only mars_hot_5 retained a unique win. Its temperature-only limit was infinite under both allowances.

## What follows for a weather model?

This is a within-record compatibility test. It cannot establish which function to use at an unseen temperature or on a different surface. The flag uses a preceding measurement, so storing a bit alone does not suffice to update it. The rotated controls can use future information and are neither forecasts nor random draws. We assume the reported mean temperatures are exact. The result may be sensitive to small differences between nearly equal temperatures and to changes in the measurement cadence.

## Checks and reproduction

The [plan](TrendPlan.md) fixes both allowances. The [scorer](trend.py) compares separated intervals, then checks sufficiency by propagating intervals in temperature order and constructing values backward. A positive finite limit needs a tight pair. An infinite limit needs a conflict within an exact tie. The [independent replay](trend_audit.py) selects the named columns, converts to a common integer grid and uses cross products. It rotates in the opposite direction, covering the same set of shifts.

The [archive](trend.txt) contains the two nonnegative slope limits and shift counts. Run the following commands from the repository root with SOURCE pointing to the six original files. The offline suite checks the derived tables and constructed examples.

```sh
python -B frost-line/trend.py "$SOURCE" | cmp - frost-line/trend.txt
python -B frost-line/trend_audit.py "$SOURCE" | cmp - frost-line/trend.txt
```

Derived slope limits and counts from S. Spadaccia, L. Patty, N. Thomas and A. Pommerol, [Zenodo 7681502, version 1](https://doi.org/10.5281/zenodo.7681502), 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No raw observations are reproduced.
