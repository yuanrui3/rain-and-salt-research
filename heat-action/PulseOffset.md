# A replay can fail just by moving the clock boundaries

At a clock spacing of 1/1,584 of the action interval, the aligned clock gives **351/352** wrong timestamps on average. Shift the same grid by half a spacing and the optimum rises to **4,225/4,224**, just over one. The save and physical rule stay fixed. Even a decoder told the offset cannot remove this difference.

We keep the [88 equal save cells](PulseFixed.md) and two independent uniform times. The clock reports the bin containing action time t. Its boundaries are 0, 1 and all interior points (i + φ)/B for integer i. Thus B describes spacing. The aligned grid has B bins. A shifted grid has B + 1, with shorter bins at both ends.

| Offset rule | First pass | Last failure | All later spacings pass from |
|---|---:|---:|---:|
| Aligned | 176 | 1,496 | 1,497 |
| Best for each B | 88 | 951 | 952 |
| Independent uniform offset, averaged | 952 | 951 | 952 |
| Worst for each B | 953 | 1,584 | 1,585 |

A pass means at most one wrong timestamp in expectation. The search starts at B = 88. The worst offset maximizes an expectation over threshold and action times. It does not choose a worst individual action.

## Why the phase matters

The pulse resets rime for t ≤ q. A save cell identifies an interval for q. For each message, predict reset before the clock boundary closest to the cell midpoint and survival after that boundary. This majority decision is optimal by the [switch argument](PulseClock.md).

Write K for the number of equal save cells and assume B ≥ K. Each midpoint is at least half a clock spacing from either endpoint. A nearest boundary of the infinite clock grid therefore lies in [0,1] and in the save cell, with possible ties. For midpoint displacement d in units of one clock spacing, the integrated error area on that cell is

    1/(4K²) + d²/B².

In clock units consecutive midpoints differ by B/K. Modulo one they visit n = K/gcd(K,B) evenly spaced phases with equal multiplicities. Wrap the signed displacement into [−1/2,1/2). Sorting the n distinct values gives an arithmetic progression with spacing 1/n. Its variance is (n² − 1)/(12n²). Its mean is

    wrap(n(B/(2K) − φ) − (n − 1)/2) / n.

To see this, the first sorted value differs from B/(2K) − φ by an integer multiple of 1/n. Adding (n − 1)/(2n) gives the mean, which lies in [−1/(2n),1/(2n)). The two signs on (n − 1)/2 are equivalent modulo one.

The mean squared displacement D is the variance plus the square of that mean. A favorable phase sets the mean to zero. An unfavorable one makes its magnitude 1/(2n). A uniform offset gives D = 1/12 in expectation because each individual displacement is uniform. The expected number of wrong timestamps is

    351/(4K) + 351 K D / B².

When B is a multiple of 88, all midpoints move together. A half-spacing shift can then take every cell from perfect alignment to maximum displacement. For any phase D ≤ 1/4, so B ≥ 1,649 suffices. The [exact table](pulse-offset.txt) includes each transition and the selected phase examples.

## Checks

The [independent calculation](pulse_offset.py) integrates the smaller of the two label areas within each save-cell and clock-bin rectangle. Its first small-case check failed at K = 1, B = 2. The interpolation grid included edge crossings but missed the majority switch at φ = 1/2. Adding bin midpoint crossings corrected this check. The error formula and [planned comparisons](PulseOffsetPlan.md) stayed fixed.

All small grids then agreed on the extrema and integral. At each listed large grid, rectangle sums agreed at alignment, both selected extrema and offset 1/7. This synthetic timing calculation assumes a known phase and does not measure a replay clock.

[An unlogged clock offset](PulseUnknown.md) changes which label the decoder should predict.
