# The worst four-reading contrast falls to a quarter

In the [two-goal example](QuietRun.md), any individual stamp can show a one-byte frost difference. Yet from stamp 11 onward, at most one of four consecutive readings can show that difference. Averaging four readings reduces the worst attainable roughness and normal contrast by a factor of four compared with allowing intermediate goals. Both models give exactly the same worst contrast in a single reading.

## A bound on how soon a difference can return

Keep the same starts 108 and 109 and the cut at 108.5. Use exact code units centered at the cut. Let q = 3/4. A state z updates to qz ± 1/8. After k positive steps it is

    qᵏ z + M / (2 · 4ᵏ)
    M = sum over i = 0,…,k−1 of signᵢ · 3^(k−1−i) · 4ⁱ.

The first term in M is odd and every other term is even. So the displacement cannot vanish. A difference now requires the two states to straddle zero with a strict lower endpoint and an inclusive upper one. To differ again after k steps, the same half-open interval must contain the preimage of zero, −M/(2 · 3ᵏ). Thus the current gap must be **strictly greater** than |M|/(2 · 3ᵏ).

At stamp n the gap is qⁿ. Using only |M| ≥ 1 excludes lags 1, 2 and 3 starting at stamps 7, 11 and 14 respectively. For lag 3 the eight signed sums ±9 ±12 ±16 have minimum absolute value 5. That stronger bound already excludes lag 3 at stamp 11. Since the gap decreases, no four-stamp window starting at or after 11 can have two differences. A split at any single chosen stamp is attainable by the [backward construction](QuietRun.md). Over a [longer sequence](QuietDensity.md), the number of split readings grows at most logarithmically. Exhaustive enumeration finds two differences still possible in the window starting at 10.

## What reaches a fixed neural material?

At full coverage the two cells either agree or supply the ordered codes 108 and 109. Each split contributes the same vector of parameter differences at each registered site. The four-stamp mean difference is that vector times the split count divided by four. Holding the intermediate goal at 108.5 splits all four readings. Restricting the choice to endpoints permits only one in the late window.

| Allowed goals | Maximum RMS roughness contrast | Maximum RMS normal vector contrast |
|---|---:|---:|
| 108 or 109 | 0.000477252359 | 0.0000625810875 |
| Any value from 108 through 109 | 0.00190900944 | 0.00025032435 |

We averaged raw parameters before taking distances and then computed RMS over 16 fixed sites. We did not renormalize the mean normal. This is a synthetic temporal average of material parameters. It makes no prediction about camera exposure or what players see.

## Verification

The [planned audit](QuietSpacingPlan.md) compared all 131,072 endpoint histories of length 17 using two integer encodings. The first line lists minimum absolute numerators at lags 1 through 12. The next two lines give the parity-only exclusion stamps and maximum split counts for windows starting at 0 through 14. Each set bit in the masks represents a split during stamps 14 through 17, earliest stamp first in the low bit. We evaluated one history per mask and the continuous control directly through the network, comparing with the count formula to absolute tolerance 10⁻¹³.

```
minimum 1 1 5 7 19 31 11 1 37 2039 307 2479
exclusion 7 11 14
maximum 4 4 4 4 4 3 3 2 2 2 2 1 1 1 1
late masks 0 1 2 4 8
endpoints 0.000477252359 6.25810875e-05
continuous 0.00190900944 0.00025032435
```

Run `python -B inheritance/test_quiet_spacing.py`. The timing proof uses exact states. Only the material evaluation uses floating point.
