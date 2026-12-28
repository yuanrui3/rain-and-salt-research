# A calibration change can hide the event we are trying to measure

At a fixed ±10 µm error budget, what matters is which readings share the same offset. In the [eleven invented histories](ContactRead.md), a calibration change at the instant of eviction can make a 10 µm step impossible to distinguish from no step at all. This remains true with no other reading error. The two histories have different names but agree on the strict capacity threshold.

For every reported level, write the error as an offset bounded by 10 − r and a residual bounded by r, in integer micrometres. Let the offset persist independently in each of the four channels, reset it at second 6, share one across all channels within each second, or allow it to vary freely. The [full enumeration](contact-bias.txt) includes both time windows and every integer residual bound from 0 to 10.

| Offset grouping | Largest r for exact history | Largest r for loss label | Largest r for capacity label |
|---|---:|---:|---:|
| Persistent per channel | 2 | 5 | 10 |
| Reset at eviction | None | 5 | 10 |
| Shared within each second | 2 | 2 | 10 |
| Free per reading | None | None | 10 |

The table permits all seconds 0–12. The loss label includes the original ample-branch decision and bracket. With readings only from second 6, no model identifies every history or loss label. Seconds 6 and 9 remain sufficient for the capacity label throughout **within this dictionary**. The original full contact and retention checks remain necessary.

## Why two readings can succeed together

For two histories let d be the difference between true readings. A shared observation requires one offset difference per group within ±2(10 − r) and within 2r of every d in that group. These closed integer intervals intersect precisely when every absolute difference is at most 20 and the range in each group is at most 4r. One outlying value or two inconsistent values suffice to disprove a match.

For the 10 µm step, a persistent offset cannot explain the change from zero when 4r is below 10. Resetting at the step removes this comparison. For the loss label, the +11 to −11 excursion spans 22 µm across seconds. An offset fixed over those seconds preserves that distinction through r = 5. Sharing an offset only within each second gives a range of 11 there, so ambiguity starts at r = 3.

The [plan](ContactBiasPlan.md) fixes the grouping assumptions. The [oracle](test_contact_bias.py) enumerates integer offset differences and all 8,192 time subsets. No calibration behavior was measured.
