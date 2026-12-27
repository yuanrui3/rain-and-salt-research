# Local slopes recovered 42 joint rankings among 97 strict cases

At sixteen bits, bounding the neural material near each continuous frost input certified both ranking directions on 42 of 97 storm pairs where at least one channel had a strict ranking. The [global bound](FrostInputBound.md) certified none in that group. At eight bits both methods failed on every active pair.

## How the calculation changes

Start from the interval within half a grid step of each continuous frost value, clipped to [0, 1]. Track a range of possible values and signed derivatives through each layer at each site. For linear operations separate positive and negative weights. For tanh, the derivative peaks at zero and decreases with absolute input. Include zero as a possible clipping derivative whenever the correction interval touches saturation. On fully saturated intervals the derivative vanishes.

For frost times a clipped correction, add the correction interval to the product of the frost and derivative intervals. Keep the base roughness derivative inside the signed sum so cancellation is possible. For the normal combine bounds on the two tilt components using Euclidean length. Multiply by coverage, use the same normalization argument and sum the maximum changes across cells and arms at each site. Take the RMS over sites. This bounds the change of the gap by the triangle inequality. We used the local result alone and froze the decisions before checking rounded outputs.

| Bits | Group | Pairs | Roughness | Normal | Both | Gained | Lost | Missed |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 8 | All | 164 | 63 | 63 | 63 | 0 | 0 | 1 |
| 8 | Strict | 97 | 0 | 0 | 0 | 0 | 0 | 1 |
| 8 | Active | 101 | 0 | 0 | 0 | 0 | 0 | 1 |
| 16 | All | 164 | 112 | 113 | 107 | 44 | 0 | 33 |
| 16 | Strict | 97 | 47 | 47 | 42 | 42 | 0 | 32 |
| 16 | Active | 101 | 49 | 50 | 44 | 44 | 0 | 33 |

Active means positive reference coverage somewhere. Gained and lost compare joint certificates with the global method. Missed counts joint certificates from the [observed field bound](FrostMargin.md) absent here. Of the 107 joint successes at sixteen bits, 63 had no coverage and 44 had some coverage. Across all 164 pairs the actual rounded rankings agreed on 155. An inconclusive bound does not predict a reversal. With the [signed input change](FrostSigned.md), the intervals identified all nine changes at sixteen bits.

The [design](FrostLocalPlan.md) followed the global negative result. The [implementation](frost_local.py) checked every measured field change. The [tests](test_frost_bounds.py) separately propagated 60-digit scalar intervals on the first and last active pairs for all sites, cells, arms and depths. No measured perturbation exceeded the local bound. Floating-point interval calculations lack outward rounding. This check on one frozen synthetic material cannot establish speed, image quality or generalization to new storms.
