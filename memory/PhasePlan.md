# Does a shared rounding grid preserve a five-bit save?

The [input guarantee](MarginResults.md) allowed any error up to half a grid spacing. A fixed grid couples the errors at different readings. Even when some errors can cross a threshold, the grid may avoid all of them at a particular alignment. How much alignment freedom is there?

Keep the same 512 synthetic training nights and the 30 cuts in the 31-cut row of [the original partition](changes.txt). No fitting. Use the gap midpoints as primary thresholds and the original upper readings as controls. Both give the same nominal labels. Keep all thresholds exact. Round each input to the closest point of the infinite grid (k + p) / D with D = 2ᵇ, k integer and a single shared phase p in [0,1). Round halfway cases upward, then clip the result to [0,1]. Codes increase at threshold equality.

The primary test asks whether the ordinary zero-phase grid at **b = 16** preserves all 2,048 nominal labels with midpoint cuts. One changed reading fails. Also count histories changing labels between solver steps and within-step order pairs that collapse at phase zero. Report all b from 12 through 24 for both tables, regardless of the primary outcome. An individual grid's success need not persist at a finer spacing.

## Measuring alignment freedom

Report the exact fraction of the phase circle preserving all labels, whether every phase works and whether any phase works. Include isolated phases when deciding existence. Measure length under a uniform phase, without treating it as a distribution of physical noise. No per-night phases or search for a preferred alignment.

At each cut t, only the adjacent occupied values l < t ≤ h need checking because rounding and clipping are monotone. Clipping cannot change which side of t a value falls on. The first grid point at or above t has scaled coordinate Dt + u, where u is the fractional part of p − Dt. The boundary for rounding to this point or higher is half a spacing below it. The two occupied readings keep their labels across this cut exactly when

    Dl < Dt + u − 1/2 ≤ Dh.

Thus the acceptable phases form an arc with careful endpoint rules. Intersect the arcs on the same circle. Break at the phases of Dt and of each occupied neighbour plus half a scaled unit. Check each breakpoint separately and one interior point in each open interval. Sum lengths exactly using the binary64 inputs as rational numbers. Never multiply marginal success fractions.

Independently enumerate grid neighbours of each boundary reading, compare distances directly and verify the cut decision at every breakpoint and midpoint. Replay all inputs at phase zero and require agreement with the arc test. Confirm the midpoint control at 24 fractional bits accepts every phase by the earlier bound. Check ties, endpoint clipping, wrapping and isolated solutions against exhaustive dyadic examples. Any discrepancy blocks interpretation.

Run `python -B memory/test_phase.py` on constructed inputs. Only after publication run `python -B memory/phase_score.py`. This diagnostic addresses a fixed synthetic table and rounding rule. It gives no held-out error estimate or perceptual threshold.
