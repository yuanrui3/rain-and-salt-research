# Every stamp admits a split, yet late splits cannot last two stamps

Start two saturated frost cells at unrounded code values 108 and 109. At each half-hour stamp, both move one quarter of the distance to the same goal, either 108 or 109. At **any chosen stamp** there is a sequence giving different rounded bytes. But from stamp 7 onward, if the two cells differ they must agree at the next stamp, whichever endpoint comes next.

## Two different questions about history

Let t = 108.5, the only rounding boundary inside the interval. The initial pair straddles any cut in (108,109]. For any desired cut in that interval, pull it back through one step. Choose goal 108 for a cut at most 108.75 and 109 otherwise. The preimage (4 cut − goal)/3 is again in (108,109]. Starting at t and repeating this procedure constructs a sequence in reverse order for any chosen time. This is also a special case of the [gap condition](QuietBinary.md).

To ask for two successive differences under a single sequence, write x for the lower state and d for the gap. A current difference requires t − d ≤ x < t. Intersect with the condition for a difference after one more step.

| Next goal | Lower state required for both differences |
|---|---|
| 108 | t + 1/6 − d ≤ x < t |
| 109 | t − d ≤ x < t − 1/6 |

The left endpoints are included because a half tie rounds up. Both intervals are empty for d ≤ 1/6. From any two starts in [108,109] the gap at stamp n is at most (3/4)ⁿ. At n = 7 this is 2187/16384, below 1/6. The gap only shrinks thereafter.

For the selected starts, [exact enumeration](quiet_run.py) of reachable lower states through stamp 6 finds adjacent witnesses at every earlier stamp. These can be different sequences. With the intermediate goal 108.5 available, holding it constant preserves the split forever in exact arithmetic. Thus the interval relaxation can be exact for individual timestamps and still give the wrong conclusion about duration. A [four-reading average](QuietSpacing.md) also changes the worst attainable material contrast.

```
pointwise 13 13
both 0 1 2 3 4 5 6
first absent 7
gap bound begins 7
```

Run `python -B inheritance/test_quiet_run.py`. The [planned check](QuietRunPlan.md) independently rounded both trajectories for all 8,192 length-13 endpoint words using scaled integers. It checked the half-open intervals on and near the cut for gaps 1/6 and 1/6 ± 1/1024. The first row counts feasible current and next stamps across 13 queries. This result concerns exact, unfiltered bytes. It measures neither typical duration in weather data nor visibility in an image.
