# One missing point can hide either of the two large conflicts

In the [original comparison](Results.md), two of 21 unflagged flume runs required more than 1% of initial relief in extra adjustment per endpoint for three lines to share a change at 64 bins. **Each run had exactly one bin above that threshold. In each, one of the six profiles contributed just one return to that bin.** Losing that point would leave the disagreement unmeasurable. No data were removed from the original scores.

| Run | Supported bins | Bins above 1% | Minimum records lost to hide all conflicts | Supported bins left |
|---|---:|---:|---:|---:|
| T04 | 46 | 1 | 1 | 45 |
| T07 | 50 | 1 | 1 | 49 |

All other runs with adequate data at this resolution had no conflict above 1%. This includes all six runs flagged for partial coverage. T05 and T26 remain unavailable.

## Why three resolutions can rely on one observation

In T04 and T07 each of the nine resolution and threshold combinations has one conflicting bin and a minimum deletion count of one. The maximizing bins at 32, 64 and 128 subdivisions are 1, 3, 7 in T04 and 2, 5, 11 in T07. These are zero-based indices. In each run the three bins are nested.

A further deduction from these results is that the same return can account for the loss of support at every resolution in a given run. Choose a profile with one point in the coarsest conflicting bin. Its finer conflicting bins each require a point from that profile. They lie inside the coarse bin, so that point must be the same one. The three exclusions therefore do not supply independent evidence of robustness. This argument concerns the support of the comparison. The singleton need not be a limiting reading or a bad return.

At 128 bins and 1%, the four unflagged and two partial runs with conflicts each required only one deletion to hide them. At 64 bins and 0.5%, five of six unflagged runs with conflicts required one deletion. The sixth, T17, required five. In the partial group T16 required three. No minimum construction left a previously scored run without any supported bin. [Every case](deletions.txt) and [group counts](recount.txt) are available.

## Interpretation and reproduction

The [exploratory plan](SupportPlan.md) froze the grid, normalization, eligibility and tests before replay. Deleting points from a bin that remains supported can only preserve or increase its required adjustment. The minimum construction removes support instead. A renderer using these measurements to decide where to add spatial detail should show the count in the sparsest profile alongside the disagreement. Nothing here estimates sensor reliability or establishes the physical source of the discrepancy.

Derived counts from [Conti, Splinter and Turner, Zenodo v1 archive 4.1](https://doi.org/10.5281/zenodo.15718380), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No source coordinates are redistributed. Run `python dune/test_support.py` and `python dune/recount.py` offline. The latter rechecks thresholds, nested bin indices and group totals from derived records. A full source replay requires the external archive. With assertions enabled and pipeline failure checking, run `python dune/support.py --source < profiles.zip | cmp - dune/deletions.txt`. The replay matched the entire earlier bounds file before computing any deletion costs.
