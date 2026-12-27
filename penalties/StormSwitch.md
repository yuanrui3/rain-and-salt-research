# Three changes can reverse the pooled comparison

Start with the same five sites on all 164 storm pairs. Keep sites 1, 4, 7, 11 and 13, omitting site 0. On pairs **30, 151 and 58** only, exchange site 11 for site 0. The increase in normal drift under continuous frost becomes a decrease. No two changes suffice from any of the six default omissions.

This [follow-up](SwitchPlan.md) asks how much variation among storms is needed for the [moving-site result](MovingSites.md). We use zero-based indices within the 164 eligible pairs, retaining the original training order. A changed omission applies equally to both methods, both schedules and both weather orders in that pair. The selector sees both methods’ errors. The example shows sensitivity to selection, without estimating how often such a pattern arises.

## Minimum number of changed pairs

For each default omission, the first two numerical differences describe the best selection with one fewer change than required. The final two describe the first strict reversal. Mean-square differences use original squared units. RMS changes are in millionths. We minimize the signed mean-square difference, which has the same sign as the RMS change. All six reversing witnesses clear the ±10⁻⁹ RMS tie band in original units.

| Default omitted site | Changes | Previous mean-square difference | Previous RMS change | Reversing mean-square difference | Reversing RMS change |
|---|---:|---:|---:|---:|---:|
| 0 | 3 | 8.488974e-12 | 0.08079 | -2.416851e-11 | -0.23368 |
| 1 | 3 | 1.655337e-11 | 0.16008 | -1.332974e-11 | -0.13085 |
| 4 | 5 | 6.131530e-12 | 0.06386 | -9.852727e-12 | -0.10362 |
| 7 | 3 | 7.200953e-12 | 0.06772 | -2.635567e-11 | -0.25211 |
| 11 | 3 | 1.584777e-11 | 0.18246 | -9.404912e-12 | -0.10103 |
| 13 | 3 | 1.265659e-11 | 0.12695 | -1.472162e-11 | -0.14902 |

Changing one pair cannot constrain the omission in another pair. Find the largest reduction available within each pair, then take those reductions in decreasing order. Exchanging a smaller reduction for an unused larger one can only lower the total. This gives the minimum for every budget up to the reversal.

Run `python -B penalties/test_storm_switch.py`. The [ranked calculation](storm_switch.py) uses exact rational sums of binary64 energies. A [dynamic program](test_storm_switch.py) checks the minimum counts using independently regrouped values, then reconstructs both RMS scores for each witness. The results describe these previously inspected storms and one selected channel.

A [weather grouping](GroupSites.md) tests whether the duration of the common block alone can determine which site to omit for a reversal.
