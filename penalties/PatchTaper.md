# A finite error bound comes at the cost of changing the melt law

The [hard reset](PatchReset.md) lets arbitrarily close starting depths give different future frost values. We tried a different synthetic law to isolate the cause. As ice approaches melting, reduce the surviving rime smoothly according to the minimum depth reached. This makes final frost continuous in the starting depth for our two events. It can also change the answer by **54 byte levels** relative to the original law.

| Taper width (mm) | Minimum depth bits for one frost level | Pairs changed from hard reset | Maximum change | Pairs wrong with per-call multiplication | Maximum error |
|---|---:|---:|---:|---:|---:|
| 0.001 | 11 | 100 | 42 | 98 | 10 |
| 0.005 | 9 | 457 | 53 | 461 | 13 |
| 0.020 | 7 | 1,496 | 54 | 1,369 | 14 |

Pair counts use 65 initial depths and 64 warming queries, or 4,160 pairs per width. The bit minima instead cover every continuous depth in [0.98,1.02] mm at those 64 rates for a nearest endpoint grid. No width was selected for use in the simulator.

## Why the computation matters

Let x be starting depth, v the ice loss over the warm hour, h the taper width, and A(v) the final unrounded frost signal if rime survives at full strength under the [specified decay](PatchThreshold.md). The intended new signal is A(v) S((x−v)/h), with S the saturated cubic smoothstep. A negative minimum gives zero even after refreezing. We retained the original absence of deposition.

A running minimum followed by one evaluation matched the intended law in all tests. Multiplying the taper once for each call counted the same shallow minimum at the end of warming and again at the start of cooling. It already failed with one call per hour. Its rounded errors and counts remained identical at 2, 10 and 60 calls per hour. Agreement across these subdivisions therefore did not establish that the implementation matched the intended law. A [longer refinement sequence](PatchLimit.md) exposes a different limiting law.

## Where the width guarantee comes from

At fixed forcing the slope magnitude is at most 1.5 A(v)/h. With b bits the depth error cannot exceed 0.02/(2ᵇ−1) mm. Requiring the product of these bounds to be at most one before rounding gives the sufficient widths above, using A(0.98) for the largest amplitude. We checked the actual rounded errors by evaluating the limits on both sides of each relevant quantizer boundary. The first successful widths matched the sufficient widths. The [independent check](test_patch_taper.py) inverts each reachable frost threshold and compares both sides to the decoded byte. Some queries have no crossing, in which case the entire interval rounds to zero.

These widths describe an altered no-deposition model on a narrow interval. They do not bound errors against the original reset rule or validate a physical theory of ice.

[Plan](PatchTaperPlan.md) · [Calculation](patch_taper.py) · [Results](patch-taper.txt)

Each comparison row gives width, calls per hour, method, disagreement count, maximum rounded difference and one maximizing depth and query index, then the unrounded maximum and its indices. Indices start at zero. The bits rows give width, sufficient bits, first passing bits and rounded peak errors from 1 through 16 bits.
