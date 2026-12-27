# When could changing the reference change the winner?

**A stable prediction can still be sensitive to what we call correct.** In the [earlier repair comparison](Results.md), the measured drift in material contrasts under eight-bit frost was zero. Yet the errors relative to the neural reference differed across repairs. How much would that reference have to move to change the ranking if we held every prediction fixed?

For roughness, a mean change smaller than 0.002824577 in the reference contrast preserves the earlier repair’s advantage over both alternatives. For shading normals the corresponding bound is 0.000381239 in Euclidean distance between contrasts. The ordering of the other two paths has much less protection. A smaller guarantee alone does not imply a reversal.

## Three paths with zero measured drift

FC refines only the weather before the time skip. CC uses coarse steps throughout. CF refines only the skip. The [calculation](target_radius.py) uses the [saved neural scores](results.txt) at ten-second fine and hourly coarse limits. This [retrospective analysis](TargetPlan.md) holds coverage and all 16 sites fixed. It uses no scores from another decoder.

All entries in the last three columns are **millionths**. The first two are sufficient limits. Stay strictly below either applicable limit to preserve the row’s ranking. The last column is an upper bound on the mean contrast displacement needed to reach a tie if the reference may be any contrast field. It does not imply a realizable material or a change that a player could see.

| Channel | Better | Worse | Safe contrast | Safe endpoint | Tie upper |
|---|---|---|---:|---:|---:|
| rough | FC | CC | 2824.577 | 1412.288 | 3104.106 |
| rough | FC | CF | 2922.823 | 1461.411 | 3202.352 |
| rough | CC | CF | 98.245 | 49.122 | 6026.929 |
| normal | FC | CC | 381.239 | 190.619 | 417.636 |
| normal | FC | CF | 393.547 | 196.773 | 429.944 |
| normal | CC | CF | 12.308 | 6.154 | 811.184 |

A contrast is the wet-first value minus the dry-first value. Displacement averages absolute changes in scalar contrasts or lengths of changes in vector contrasts over pairs and sites. Endpoint displacement instead averages changes in the two individual histories, before subtraction. Equal shifts can cancel. Opposite shifts can double the mean endpoint displacement in the contrast. Normal distances here are neither angles nor errors in reflected light.

## Proof for a shared reference

Let a and b be the schedule-averaged errors of paths A and B with a < b. Write d for B’s RMS change across the early and late schedules. The same reference T is used for both paths and schedules.

* **Lower bound.** Moving T by mean distance r changes each error by at most r by the triangle inequality. The new gap is at least b − a − 2r. An average endpoint displacement below (b − a)/4 also suffices since contrast displacement is at most twice endpoint displacement.
* **Upper bound.** At each site and pair, average B’s two predicted contrasts to obtain one shared field M. The mean distance of M from T is at most b by convexity. B’s average error against M is at most d/2 by the RMS inequality. Assume d < b − a. Move T a fraction (a + b + d)/(2b) toward M. The displacement is at most (a + b + d)/2. By convexity B’s new loss is at most (b − a)/2. Meanwhile the sum of the two new losses is at least the mean distance between the predictions, which is at least b − a. Thus B is at least as good as A. Continuity guarantees a tie along this segment.

The [numeric bounds](target_radius.txt) enclose each input by half its last printed unit plus an absolute 10⁻¹¹ and relative 10⁻⁹ allowance. This also covers small nonzero drift within that allowance. Safe limits round down and the upper limit rounds up.

## Why the exact distance is unknown

Consider one site and identical schedules. Start at reference contrast zero. Contrasts −0.1 and 0.3 tie when the reference reaches 0.1. Contrasts 0.1 and 0.3 give the same original errors and drift but tie at 0.2. A slightly larger shift reverses either comparison. These examples attain the two bounds with d = 0.

For roughness, endpoints 0.5 ± x/2 realize contrast x. Two unit normals (±x/2, 0, √(1 − x²/4)) realize the vector contrast (x, 0, 0). Even these constraints allow both examples. They do not establish that any particular shader produces the required changes. Establishing a ranking for a different decoder would require a separate matched evaluation.

From the repository root run `python -B inheritance/test_target_radius.py` for constructed examples, `python -B inheritance/target_radius.py` for the table and `python -B inheritance/check_target_radius.py` for the independent decimal checks.
