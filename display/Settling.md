# When is a repeated frame independent of its past?

In this synthetic test, **all 54 sample bytes could still depend on their starting values after 64 identical draws** if we rounded the accumulated state after every draw. Yet every one of the nine lights retained its original material winner after eight draws when the starting states came from a common sequence of those lights. The distinction is between reproducing a byte and reproducing a comparison.

We used the same two samples, nine lights and three responses as the [two-frame comparison](README.md). R is the reference, N flattens the normals and W changes the highlight width. For each light, add the absolute byte errors at the two samples for N, then subtract the corresponding sum for W. Positive values favor W. The baseline rounds each instantaneous response once. This [exploratory extension](SettlingPlan.md) isolates a scalar half blend. It makes no assertion about any specific renderer.

## Two places to round

Measure intensity z in byte units, with 0 ≤ z ≤ 255. Start at an integer h in the same range. Average the previous value with z on every draw. Round to the nearest integer with halves upward.

* **Only at readout.** After n draws the unrounded state is z + (h − z)/2ⁿ. The distance between extreme starts is less than one byte by draw eight. That does not guarantee a common output. At z = 127.5, starts 0 and 255 stay on opposite sides of the rounding threshold at every finite n in exact arithmetic.
* **After each draw.** Write m = floor(z) + 1. One update on integer h is floor((h + m)/2). Subtracting m reduces this to halving an integer difference with downward rounding. After n draws the state is m + floor((h − m)/2ⁿ). Since −256 ≤ h − m ≤ 254, by draw eight each result has reached a fixed point, either m − 1 or m. Which point it reached can still depend on h.

## What changed in the nine lights?

We allowed all integer starting bytes. Shared starts give R, N and W the same initial value at a sample. Independent starts let them differ but retain a single R for both errors. The two samples may start differently. Counts of variable slots retain repetitions. A tie and a reversal can both be possible at one light.

| Rounding | Draws | Variable slots out of 54 | Lights with possible tie, shared / independent | Lights with opposite strict winner, shared / independent |
|---|---:|---:|---:|---:|
| At readout | 8 | 54 | 0 / 1 | 0 / 0 |
| At readout | 16 or 64 | 0 | 0 / 0 | 0 / 0 |
| Each draw | 8, 16 or 64 | 54 | 1 / 1 | 0 / 1 |

For light 5/13 X, an initial (R,N,W) of (255,0,0) at both samples settles at (31,33,28). This gives a difference of −2 instead of the baseline +6. These deliberately extreme starts need not be attainable under a common illumination history. See [all ranges](settling.txt) in baseline, shared minimum–maximum and independent minimum–maximum order.

## What if the previous lighting was shared?

A common preceding light can produce different starting bytes for different materials. After seeing the ranges, we tested [all 81 ordered light pairs](PredecessorPlan.md). Each model began at its own rounded response to the preceding light. With per-draw rounding, eight repeats of the current light preserved the strict baseline winner in all 81 cases. Copying the preceding reference bytes to both candidates gave the same winner counts. The [score ranges](predecessor.txt) differed.

A [further check](InvariantPlan.md) covers any finite sequence of the nine lights before the final eight repeats. Initialize each model by rounding its own response to the first light. For eight test lights even unrestricted initial bytes preserve the strict winner. For 5/13 X we can exclude the reversal using two properties.

1. Each N byte starts at least 34 and every light preserves that bound.
2. The two W bytes start with sum at least 57. For every light their two update offsets m₁ and m₂ sum to at least 58. If the previous sum was S, the next sum is at least ceil((S + m₁ + m₂ − 2)/2) because each integer numerator loses at most one to parity. Thus S ≥ 57 persists.

After eight final draws at 5/13 X, each N byte must be 34. Each R byte is 30 or 31, and each W byte is 28 or 29. Both W bytes cannot be 28. Even allowing R to be 31 twice, N has total error at least 6 and W has at most 5. The score difference is at least +1. This sufficient bound does not claim the minimum is attained.

Run `python settling.py` for the ranges, `python test_settling.py` for direct iteration, `python predecessor.py` for the paired starts and `python invariant.py` for the [invariant check](invariant.txt). All statements concern the specified arithmetic and light set. Motion, exposure changes, spatial filtering and history rejection could change the result.
