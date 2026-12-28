# The rime grid hides exact distinctions

Adding initial rime values between the original extremes increased the number of distinct roughness sequences in **all 21 nonsingleton families**. The largest count rose from 6,355 to 7,547. Both fit in 13 bits, but two individual families crossed a binary boundary. At one level of allowed error neither the ideal lookup count nor the physical restart count changed in any of the 26 families.

| Family (zero based) | Original exact messages | Expanded exact messages | Bits before | Bits after |
|---:|---:|---:|---:|---:|
| 1 | 925 | 1,057 | 10 | 11 |
| 20 | 1,823 | 2,056 | 11 | 12 |
| 22 (largest) | 6,355 | 7,547 | 13 | 13 |

## What changed

We used the [same forecast](PatchBits.md) and charged only a fixed-width index within a known family. Each family fixes initial heat, packed bytes and forcing. The decoder must predict both materials at all 16 centres for every sampled minute of a 184-minute cold continuation. We retained the original rime and all admitted multiples of 1/65,535. The five liquid starts remained singletons.

For each icy family we interpolated the unrounded frost signal between its two extreme trajectories at each minute. A new frost code begins at a half-integer. We pooled these boundaries over time and added one candidate in the middle of every resulting interval. This targets distinctions a uniform grid can miss even when its endpoints are accurate. Every new start preserved the initial packed bytes. Direct replay reproduced the intended frost codes at the added points.

The [full table](patch-fill.txt) pairs original and expanded counts for candidates, exact sequences, lookup messages at tolerance one and [admissible restart messages](PatchRestart.md) at tolerance one. The last two maxima remained 20 and 29. A lookup can return separate midpoints. A restart must choose one admitted initial state for its whole prediction. Neither measure charges shared tables or establishes visual similarity.

[Plan](PatchFillPlan.md) · [Calculation](patch_fill.py) · [Independent check](test_patch_fill.py). The check uses scalar replay from zero and unit rime to locate boundaries, rebuilds the two material tables and covers states from the opposite end. It checks the archived summaries before testing changes.

## A precise continuous comparison

The finite result alone cannot certify every possible initial rime. As a separate follow-up we defined a model on the closed interval between each family's original extrema. Freeze the two unrounded frost signals per minute from scalar replay as exact binary64 constants a and b. At the same normalized rime x in [0,1] for all minutes, use a + (b − a)x in exact arithmetic. The gate and byte lookup at each minute remain fixed. The only variable is x.

For each minute, start at floor(a + 1/2). For each higher integer j through floor(b + 1/2), form the rational crossing (j − 1/2 − a)/(b − a). A constant signal has no crossings. Sort across minutes and apply all changes at the same location together. Half-up rounding assigns the boundary to the new code. This includes a final change exactly at x = 1 and avoids counting an impossible intermediate state between simultaneous changes.

Across the 26 families the [sweep](patch-sweep.txt) found 48,581 changes, with no simultaneous changes within a family and no upper endpoint tie. The complete ordered lists of frost vectors matched the expanded finite samples after consecutive repeats were removed. Consequently both models offer the same output sequences and available restart predictions for these queries. The columns report family, distinct crossing locations, locations changing multiple minutes, a change at one, exact messages and the two tolerance-one message counts.

This is exact for the specified interpolation of rounded machine constants. It excludes rime values outside the original extrema, even if they pack to the same bytes. It gives no guarantee about another solver, another forecast, physical reachability or a continuous-time camera.

[Follow-up plan](PatchSweepPlan.md) · [Rational sweep](patch_sweep.py) · [Integer checks and direct comparison](test_patch_sweep.py). The checks include constructed ties at both endpoints and simultaneous interior changes.
