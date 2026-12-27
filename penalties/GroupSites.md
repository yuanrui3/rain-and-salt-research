# A rule based only on duration can reverse the ranking

The [three-pair example](StormSwitch.md) picked storms by index. Can a rule use a weather category instead? **751 of 7,776 duration rules reversed the sign** of the difference in mean squared normal drift with continuous frost. None of the 36 rules based solely on the wet block’s air temperature sign reversed it.

We designed this [sensitivity check](GroupPlan.md) after seeing the earlier reversals. Each rule omits one of sites 0, 1, 4, 7, 11 and 13 in each group. Only the group determines which site is missing. All pairs retain equal weight. The five sites scored within each pair are shared by both weather orders, schedules and methods. We searched the whole rule class using the same 164 synthetic training pairs. Counts describe possible selections. They give no estimate of how often a reversal would occur in practice.

| Grouping | Negative | Zero | Positive |
|---|---:|---:|---:|
| Duration | 751 | 0 | 7025 |
| Cold | 0 | 0 | 36 |
| Joint | 5181488 | 0 | 55284688 |

The common block lasted 24, 32, 40, 48 or 56 minutes, with 38, 33, 43, 25 and 25 pairs respectively. Cold means negative air temperature in the wet block. The two groups, nonnegative then negative, contained 83 and 81 pairs. Joint groups follow increasing duration, nonnegative before negative at each duration. Their sizes were 18, 20, 17, 16, 22, 21, 8, 17, 18 and 7.

| Grouping | Extreme | Difference of mean squares | RMS difference in millionths | Omitted sites in group order |
|---|---|---:|---:|---|
| Duration | Min | -3.770927e-11 | -0.370685 | 13 7 7 7 11 |
| Duration | Max | 3.086020e-10 | 3.373444 | 11 11 11 11 7 |
| Cold | Min | 3.769344e-11 | 0.432532 | 11 7 |
| Cold | Max | 2.334613e-10 | 2.210640 | 7 11 |
| Joint | Min | -4.709022e-11 | -0.471367 | 13 13 7 4 7 13 13 7 11 13 |
| Joint | Max | 3.111326e-10 | 3.383207 | 11 11 11 13 11 11 11 11 7 7 |

We subtract main from both. The extrema optimize the difference of mean squares. The accompanying RMS differences show the same sign and all six clear the ±10⁻⁹ RMS band. The counts use strict signs before applying any RMS band.

The [calculation](group_sites.py) converts binary64 energies to integers with one common power-of-two denominator. It splits groups in half and counts opposite sums by binary search, preserving multiplicity. The [check](test_group_sites.py) enumerates every mapping using the second arithmetic order. Run `python -B penalties/test_storm_sites.py`.

Can [a different choice of sites](JointSites.md) protect both the weather comparison and displacement recovery?
