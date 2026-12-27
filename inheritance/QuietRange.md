# When can we forget a difference in rime?

If two histories produce the same frost byte today, can any shared sequence of future goals separate them? In the fully frozen cell we can answer exactly. We can also find the first possible difference and the last possible difference, if one exists. This requires the two underlying states and bounds on future forcing. A [count of matching bytes](QuietWindow.md) alone lacks that information.

## One interval per rounding threshold

Measure rime in unrounded code units from 0 through 216.75. Round to the nearest integer with half ties upward. Keep the saturated coverage and thickness gates fixed. In each half hour both states move one quarter of the distance to a common goal, chosen freely from [a,b] at every step. Let x ≤ y be their initial values. Equal starts always agree. Otherwise set p = (3/4)ⁿ.

At step n the states are px + (1 − p)g and py + (1 − p)g for the same g in [a,b]. For positive n this g is a weighted average of the goals with positive geometric weights. Every such g is attainable by keeping the goal constant. At n = 0 the choice has no effect.

The bytes differ if some half-integer t lies strictly above the lower value and at or below the higher one. For each t this is possible exactly when

    px + (1 − p)a < t
    py + (1 − p)b ≥ t.

Necessity follows by taking the two extremes. For sufficiency at n > 0 choose g = max(a, (t − py)/(1 − p)). This lies within the allowed interval. If the maximum chooses a, the first inequality keeps the lower state below t. Otherwise the higher state equals t and the gap p(y − x) is positive. At n = 0 the conditions apply directly.

Each inequality changes truth at most once because its left side moves monotonically toward a fixed limit. If the limit is exactly t, the trajectory retains its initial side at every finite step. Otherwise [the algorithm](quiet_range.py) brackets a change by doubling the step count and finds the first changed stamp by integer bisection. Intersect the two time intervals for each cut, then take their union. An empty union certifies agreement from the start. For a nonempty bounded union the first permanently safe stamp is one after its largest endpoint.

An unbounded interval also gives a single sequence that keeps the bytes different forever after its start. Taking limits forces a ≤ t ≤ b. Reach the cut using the witness above and then set the goal to t. The two signed distances from t are multiplied by 3/4 each step. Their sides of the rounding decision remain fixed. This argument requires exact arithmetic.

## What the audit found

We crossed all 45 ordered start pairs with all 45 closed goal intervals on a nine-value grid spaced a quarter code apart around 108.5. Counts are properties of this [designed grid](QuietRangePlan.md).

| Cases | Never differ | Can differ only for bounded times | Can differ indefinitely |
|---|---:|---:|---:|
| All 2,025 | 591 | 578 | 856 |
| 945 agreeing at the start | 591 | 114 | 240 |

With a constant goal, 147 cases always agreed. In 66 of them the closed interval containing both starts and the goal spanned multiple codes, so a simple single-bin check would miss them. An additional breakdown found that only 18 of those 66 had distinct starts. For example, 107.50 and 107.75 both round to 108. With goal 109 both first round to 109 on step four. They can change code together without ever disagreeing.

```
all 591 578 856
agree 591 114 240
constant safe 147 spanning hull 66
```

Run `python -B inheritance/test_quiet_range.py`. The [check](test_quiet_range.py) advances the reachable lower-state interval and the gap, then tests whether the upper state can reach the first cut above the smallest lower state. It compares all 17 stamps from 0 through 16. By step 16 each extreme is within 2(3/4)¹⁶ < 1/4 of its limit. Every distinct limit and cut on this grid are at least 1/4 apart. Equality at the limit cannot switch sides. This proves the remaining tail on this grid. We also replayed endpoint witnesses, recovered the single disagreement at K + 1 in all 67 earlier exact examples and checked all 217 cuts across the full range.

This certificate covers only the frost byte under the specified update. For goals restricted to [two weather settings](QuietBinary.md), the same test is exact when the initial gap is at least a third of their span. It cannot justify deleting state needed by other outputs, changes in coverage, thaw, different forcing bounds or [rounded state updates](QuietLimit.md).
