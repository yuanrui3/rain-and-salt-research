# Exact repeats settled 47 of 71 uncertain comparisons

At eight bits the [signed interval calculation](FrostSigned.md) left 71 storm pairs unresolved. Checking for repeated shader inputs within each arm settled 47 of them. Two retained both continuous rankings and 45 changed at least one. A more general cancellation rule gave exactly the same decisions in this sample.

## Which inputs cancel?

At each registered site, write the material outputs in wet early, dry early, wet late and dry late order as A, B, C and D. The signed field is B + C − A − D. At the same site and phase, a deterministic material produces identical outputs from the same coverage byte and frost code.

The simpler test requires identical inputs for A and C and for B and D. The more general test pairs the two positive inputs with the two negative ones in either order, respecting multiplicity. For example, A and B might share one input while C and D share another. In either case the signed field vanishes exactly. We set that arm’s drift interval to zero. Other intervals stay unchanged.

## Results

Each row applies separately to both rules. We checked that the more general rule added no arm detections. Lower and higher count arms with a forced zero under each training weight. The last column counts wrong [point decisions](FrostPoint.md) now decided correctly at eight bits. Subset always means the same 71 pairs unresolved by the original byte intervals.

| Bits | Group | Lower | Higher | Agreement | Change | Unresolved | Point errors resolved |
|---|---|---:|---:|---:|---:|---:|---:|
| 8 | All | 126 | 116 | 80 | 60 | 24 | 19 |
| 8 | Subset | 47 | 46 | 2 | 45 | 24 | 19 |
| 16 | All | 56 | 55 | 155 | 9 | 0 | — |
| 16 | Subset | 0 | 0 | 63 | 8 | 0 | — |

A zero in one arm need not settle the comparison. Neither rule lost or reversed a prior definite decision. No measured gap lay outside its interval, no measured label was excluded and no definite decision was wrong. The [next check](FrostShared.md) compares inputs across arms on the remaining 24 pairs.

The [design](FrostCancelPlan.md) uses the same 164 synthetic training pairs, 16 sites, frozen neural material and reference coverage. The [replay](frost_cancel.py) checked every forced zero with exact ratios of the binary outputs. Run `python -B penalties/test_frost_shared.py` for [controls and table checks](test_frost_shared.py). Changing phase or site can invalidate the identity.
