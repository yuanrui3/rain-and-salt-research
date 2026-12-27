# Same weather, four differences or 1,170?

We replayed the **same** sequence of endpoint choices under four storage rules. We chose this sequence because it causes a [known fixed-point cycle](QuietStorage.md). It is an adverse example for one representation. It provides no estimate of typical weather behavior.

The starts are the two ends of one frost-code interval. A common goal bit chooses the lower or upper end. Both states move a quarter of the way toward it at each half-hour step. Count a difference if just one state reaches or exceeds the midpoint. Read before updating, beginning at stamp zero.

| Stored values | Differences in 17,520 readings | Last difference | First disagreement with exact split status |
|---|---:|---:|---:|
| Exact rational | 4 | 25 | None |
| Fixed point, 12 fractional bits | 1,170 | 17,515 | 40 |
| Binary64, offset from 108 | 4 | 25 | None |
| Binary64, full code value | 4 | 25 | None |

Both binary64 replays matched the exact **difference indicator** at every stamp. This does not imply that the states themselves matched. The fixed-point rule rounds the updated value to the nearest grid point with half ties to even. From stamp 25 the same split pair returned every 15 steps. Three earlier differences bring its total to 1,170. The exact state retained a shrinking gap, but the two values stopped straddling the midpoint during the remaining observations.

```
exact 4 25 none
fixed 1170 17515 40
offset 4 25 none
code 4 25 none
```

Run `python -B inheritance/test_quiet_replay.py`. The [planned check](QuietReplayPlan.md) compares centered and uncentered integer recurrences, rational rounding of fixed-point updates and a rational calculation rounded back to binary64 after each floating operation. It also checks every return of the selected pair. These are arithmetic controls for a single code interval. Under [independent fair choices](QuietChance.md) the fixed-point pair eventually agrees almost surely. No engine data or visual threshold enters the calculation.
