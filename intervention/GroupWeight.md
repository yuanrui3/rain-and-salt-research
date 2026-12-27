# Equal weight per group or per point changes the winner

Two invented heater groups use the same eight anchor names. Both have a joint contrast at *shared*. Group 21 also has one at *physical*, where we gave the heated reference a light response. The eligible points stay fixed for both candidates. X adds 3/16 mm to one heated raw prediction in group 20. Y adds 2/16 mm to each of two in group 21. We measure absolute error in the signed thickness response. Smaller is better.

| Joint score in mm | X | Y | Lower error |
|---|---:|---:|---|
| Group 20, one point | 3/16 | 0 | Y |
| Group 21, two points | 0 | 1/8 | X |
| Equal weight per group | 3/32 | 1/16 | Y |
| Equal weight per joint point | 1/16 | 1/12 | X |

The group contributing two contrasts receives half the weight in one average and two thirds in the other. For the state score both groups contribute eight points. Both averages give X an error of 3/256 mm and Y an error of 1/64 mm. The choice of unit matters even when no predictions or selection rules change. On [the storm comparison](../penalties/FoldMass.md), equalizing fold weights preserved all five drift directions.

## Why a missing point can matter outside the joint set

We removed each of 32 branch endpoints in turn for each candidate. The other group always retained its original scores. Every omission withheld the affected group's state mean. The [original scorer](pair.py) also requires predictions at every visible reference point before returning the joint mean.

| Omitted endpoint | Cases per candidate | Joint points alone suffice to calculate a mean | Scorer returned the joint mean |
|---|---:|---|---|
| Joint | 6 | No | No |
| Other visible | 22 | Yes | No |
| Hidden | 4 | Yes | Yes |

Thus a reduction that checks only joint inputs would silently accept 22 incomplete submissions per candidate. We retained the stricter rule and withheld each two-group average if either contributing mean was unavailable. The [material audit](MaterialValidity.md) separately tests changing one material field while retaining the endpoint.

## Reproduction

Run `python -B intervention/test_group_weight.py`. The [reader](group_weight.py) keys rows by group, anchor and branch. The [independent calculation](test_group_weight.py) scans each endpoint directly and subtracts errors between branches. We tested reordered records, invalid units, duplicates and unknown indices. The [design](GroupWeightPlan.md) anticipated this reversal. Both candidates are constructed arithmetic examples. These counts do not measure model performance.

Rows give group 20 count and mean, group 21 count and mean, then group and point averages in mm. Omission counts follow the table order.

```
X joint 1 3/16 2 0 3/32 1/16
X state 8 3/128 8 0 3/256 3/256
X omissions 6 22 4
Y joint 1 0 2 1/8 1/16 1/12
Y state 8 0 8 1/32 1/64 1/64
Y omissions 6 22 4
```
