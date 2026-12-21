# Reassigning two lights changed the size of the drift gap but never its sign

With eight-bit frost and all 164 storm pairs, the higher training weight increased drift under every one of the 12,870 equal splits. The gap ranged from about 334 to 1,727 trillionths of a squared unit lamp response. No allocation gave the opposite ranking.

A positive gap means greater drift at the higher training weight. We first took the wet-first minus dry-first diffuse response at each of two update schedules. We squared the difference between those two contrasts, averaged over sites and storms, and subtracted the lower-weight average from the higher-weight one. The response was unit diffuse lighting of the reconstructed normal. We kept the original reference ice coverage.

![Ranges of squared drift gaps for both frost representations with and without pair 30](assign.svg)

## What the comparison holds fixed

The [protocol](AssignmentPlan.md) assigns two lights at 45° from vertical to the same 16 registered sites. X leans toward the positive x axis. Y leans toward the positive y axis. Fixing the number of Y sites fixes the histogram of light directions. Every site has one light. No site's light changes across storms, weather orders, schedules or predictors. Every normal faces both lights. At eight Y sites, the only difference between assignments is which eight locations receive Y.

Across all 65,536 assignments, both eight-bit comparisons and the full continuous comparison stayed positive. With continuous frost and pair 30 omitted, every assignment stayed negative. Some bars in the last panel come close to zero. Both lights differ from the overhead direction that gave a positive gap in the [fixed-lamp test](FixedResults.md).

The [invented example](Assignment.md) illustrates why identical direction counts need not suffice. The fitted comparison reuses a synthetic training set. Its assignments impose no spatial continuity and carry no probability weights. They do not model a particular canopy or establish an effect a player could see.

## Reading the tables

Lower and upper are outward bounds on the gap multiplied by 10¹². They enclose both reconstruction paths including the [rounding allowance](FixedLampPlan.md). The extrema need not come from the same path. A positive or negative decision requires the entire interval to have that strict sign. Mixed requires opposite signs from two masks, with each sign certified on both paths. Other cases remain unresolved.

Each witness is the smallest qualifying mask written in hexadecimal. The least significant bit denotes site zero. A set bit selects Y. A dash indicates no common witness of that sign. Counts include every assignment, even if several masks give the same score.

### Eight-bit frost, all 164 pairs

| Y sites | Assignments | Lower | Upper | Decision | Positive mask | Negative mask |
|---:|---:|---:|---:|---|---|---|
| 0 | 1 | 1430.989470 | 1430.989471 | positive | `0000` | — |
| 1 | 16 | 1131.323862 | 1549.545795 | positive | `0001` | — |
| 2 | 120 | 854.117982 | 1648.660233 | positive | `0003` | — |
| 3 | 560 | 605.496793 | 1701.106265 | positive | `0007` | — |
| 4 | 1,820 | 465.447499 | 1712.235856 | positive | `000f` | — |
| 5 | 4,368 | 381.320383 | 1719.124379 | positive | `001f` | — |
| 6 | 8,008 | 334.737412 | 1723.122751 | positive | `003f` | — |
| 7 | 11,440 | 334.480420 | 1726.372467 | positive | `007f` | — |
| 8 | 12,870 | 334.349145 | 1726.534938 | positive | `00ff` | — |
| 9 | 11,440 | 334.511615 | 1726.403662 | positive | `01ff` | — |
| 10 | 8,008 | 337.761331 | 1726.146670 | positive | `03ff` | — |
| 11 | 4,368 | 341.759703 | 1679.563699 | positive | `07ff` | — |
| 12 | 1,820 | 348.648227 | 1595.436584 | positive | `0fff` | — |
| 13 | 560 | 359.777817 | 1455.387289 | positive | `1fff` | — |
| 14 | 120 | 412.223850 | 1206.766100 | positive | `3fff` | — |
| 15 | 16 | 511.338288 | 929.560221 | positive | `7fff` | — |
| 16 | 1 | 629.894611 | 629.894612 | positive | `ffff` | — |

### Eight-bit frost, pair 30 omitted

| Y sites | Assignments | Lower | Upper | Decision | Positive mask | Negative mask |
|---:|---:|---:|---:|---|---|---|
| 0 | 1 | 1439.768547 | 1439.768548 | positive | `0000` | — |
| 1 | 16 | 1138.264499 | 1559.052211 | positive | `0001` | — |
| 2 | 120 | 859.357970 | 1658.774712 | positive | `0003` | — |
| 3 | 560 | 609.211497 | 1711.542500 | positive | `0007` | — |
| 4 | 1,820 | 468.303005 | 1722.740370 | positive | `000f` | — |
| 5 | 4,368 | 383.659772 | 1729.671155 | positive | `001f` | — |
| 6 | 8,008 | 336.791016 | 1733.694056 | positive | `003f` | — |
| 7 | 11,440 | 336.532447 | 1736.963710 | positive | `007f` | — |
| 8 | 12,870 | 336.400366 | 1737.127177 | positive | `00ff` | — |
| 9 | 11,440 | 336.563833 | 1736.995096 | positive | `01ff` | — |
| 10 | 8,008 | 339.833487 | 1736.736527 | positive | `03ff` | — |
| 11 | 4,368 | 343.856388 | 1689.867771 | positive | `07ff` | — |
| 12 | 1,820 | 350.787173 | 1605.224538 | positive | `0fff` | — |
| 13 | 560 | 361.985043 | 1464.316046 | positive | `1fff` | — |
| 14 | 120 | 414.752831 | 1214.169573 | positive | `3fff` | — |
| 15 | 16 | 514.475332 | 935.263044 | positive | `7fff` | — |
| 16 | 1 | 633.758995 | 633.758996 | positive | `ffff` | — |

### Continuous frost, all 164 pairs

| Y sites | Assignments | Lower | Upper | Decision | Positive mask | Negative mask |
|---:|---:|---:|---:|---|---|---|
| 0 | 1 | 72.697927 | 72.697928 | positive | `0000` | — |
| 1 | 16 | 55.554555 | 78.983268 | positive | `0001` | — |
| 2 | 120 | 41.775130 | 83.740679 | positive | `0003` | — |
| 3 | 560 | 30.436180 | 86.464756 | positive | `0007` | — |
| 4 | 1,820 | 23.197361 | 87.077253 | positive | `000f` | — |
| 5 | 4,368 | 18.958232 | 87.356485 | positive | `001f` | — |
| 6 | 8,008 | 16.670866 | 87.514057 | positive | `003f` | — |
| 7 | 11,440 | 16.643593 | 87.621241 | positive | `007f` | — |
| 8 | 12,870 | 16.651076 | 87.633181 | positive | `00ff` | — |
| 9 | 11,440 | 16.663016 | 87.640664 | positive | `01ff` | — |
| 10 | 8,008 | 16.770201 | 87.613392 | positive | `03ff` | — |
| 11 | 4,368 | 16.927773 | 85.326025 | positive | `07ff` | — |
| 12 | 1,820 | 17.207005 | 81.086896 | positive | `0fff` | — |
| 13 | 560 | 17.819501 | 73.848077 | positive | `1fff` | — |
| 14 | 120 | 20.543579 | 62.509127 | positive | `3fff` | — |
| 15 | 16 | 25.300990 | 48.729702 | positive | `7fff` | — |
| 16 | 1 | 31.586330 | 31.586331 | positive | `ffff` | — |

### Continuous frost, pair 30 omitted

| Y sites | Assignments | Lower | Upper | Decision | Positive mask | Negative mask |
|---:|---:|---:|---:|---|---|---|
| 0 | 1 | −13.021685 | −13.021684 | negative | — | `0000` |
| 1 | 16 | −15.804980 | −5.932903 | negative | — | `0001` |
| 2 | 120 | −17.091127 | −0.574230 | negative | — | `0003` |
| 3 | 560 | −18.122266 | −0.374943 | negative | — | `0007` |
| 4 | 1,820 | −18.512836 | −0.259995 | negative | — | `000f` |
| 5 | 4,368 | −18.674676 | −0.155505 | negative | — | `001f` |
| 6 | 8,008 | −18.764992 | −0.138889 | negative | — | `003f` |
| 7 | 11,440 | −18.801492 | −0.140362 | negative | — | `007f` |
| 8 | 12,870 | −18.808506 | −0.142610 | negative | — | `00ff` |
| 9 | 11,440 | −18.810754 | −0.149624 | negative | — | `01ff` |
| 10 | 8,008 | −18.812227 | −0.186124 | negative | — | `03ff` |
| 11 | 4,368 | −18.795611 | −0.276440 | negative | — | `07ff` |
| 12 | 1,820 | −18.691121 | −0.438281 | negative | — | `0fff` |
| 13 | 560 | −18.576173 | −0.828851 | negative | — | `1fff` |
| 14 | 120 | −18.376887 | −1.859989 | negative | — | `3fff` |
| 15 | 16 | −13.018213 | −3.146137 | negative | — | `7fff` |
| 16 | 1 | −5.929432 | −5.929431 | negative | — | `ffff` |

## Checks

For each of four comparisons and two reconstructions the [scorer](assign_score.py) checked the sorted bounds against all 65,536 assignments. It recovered both uniform controls from the [fixed-lamp archive](fixed.txt). A separate 60-digit calculation of the two projected responses checked the per-site mean squares within 10⁻¹⁹ for each arm. The [independent checker](assign_check.py) builds combinations directly and verifies all ranges, decisions and witnesses against the stored site totals.

The [archive](assign.txt) gives the common denominator per comparison, the signed X and Y numerators by path and site, and the exact ranges with decimal integer masks. Sum the chosen numerators and divide once by the common denominator. From the repository root run the following with the [reproduction environment](../README.md).

```sh
python -B normal-geometry/assign_score.py | cmp - normal-geometry/assign.txt
python -B normal-geometry/assign_check.py
python -B normal-geometry/assign_report.py
python -B normal-geometry/assign_figure.py | cmp - normal-geometry/assign.svg
```
