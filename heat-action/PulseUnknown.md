# What if the save omits the clock offset?

When the clock offset was known and uniformly distributed, **952** was the first spacing denominator that kept the mean below one wrong timestamp for every finer grid. Omitting the offset raised that number to **1,761**. At 392 spacings the known-offset design passed and the hidden-offset design failed.

The [offset study](PulseOffset.md) used 88 equal save cells and a continuous threshold q. The pulse resets the rime when its time t is at or before q. We again draw q, t and the clock offset φ independently and uniformly on [0,1). The decoder receives the save cell and the integer label floor(Bt − φ), including −1 at the left edge. It has no other timing information. This test starts at B = 176, twice the number of cells.

| Spacing denominator B | Mean with known offset | Worst known offset | Mean with hidden offset |
|---:|---:|---:|---:|
| 176 | 1,521/1,408 | 1,755/1,408 | 117/88 |
| 952 | 1,246,167/1,246,168 | 2,492,451/2,492,336 | 113,607/113,288 |
| 968 | 10,647/10,648 | 21,411/21,296 | 10,647/10,648 |
| 1,760 | 140,517/140,800 | 140,751/140,800 | 35,217/35,200 |
| 1,761 | 121,044,391/121,288,288 | 121,044,417/121,288,288 | 60,572,525/60,644,144 |

The first hidden-offset pass occurs at 968. Even the worst known offset can be easier than an unknown random offset, as at 1,760. A decoder given the offset can move its decision boundary on each replay.

## Which decision is optimal?

Write m for the midpoint of a save cell and K for the number of cells. Conditional on integer label j, the density of t is proportional to a triangle centered at (j + 1)/B with half-width 1/B, restricted to the unit interval. This follows by measuring the offsets φ for which the label equals j.

For interior labels the triangle is symmetric. The conditional distribution of q is also symmetric about m, independent of the clock. Hence a majority predicts reset when (j + 1)/B ≤ m. At the left endpoint the clipped triangle lies at or below the first cell midpoint since B ≥ 2K. The right endpoint works in reverse. Thus the same rule covers the clipped labels. This majority minimizes each of the 351 differing symbol errors, even if a decoder could emit any sequence.

The switch index is i = floor(Bm). Given the actual offset, the switch lies at (i + φ)/B. It always stays inside the save cell. Integrating the absolute distance to q over that cell and averaging the offset gives

    1/(4K²) + [1/12 + (fractional_part(Bm) − 1/2)²] / B².

Sum this over cells and multiply by 351. The additional squared term measures the cost of losing the offset. Its maximum is 1/4, so B² ≥ 468 K² suffices at K = 88. Checking through 1,904 covers the last failure.

## Verification

The [direct calculation](pulse_unknown.py) integrates both possible label masses against each triangular weight using exact arithmetic. It chooses the majority independently for every reported label. On every scanned clock this agrees with the formula. A control that treats φ as zero rounds Bm to the nearest integer with ties down. It ties the optimum at 20 spacings and loses at 1,709. The [table](pulse-unknown.txt) gives exact expectations. The [plan](PulseUnknownPlan.md) fixes a synthetic distribution and does not describe an observed game clock.

The [integer grid check](test_pulse_grid.py) integrates over 176 phase intervals for each of the 1,562 known-offset grids and checks the hidden-offset table.

[A partial offset label](PulsePhaseBits.md) separates preserving the pass decision from matching the exact expected error.
