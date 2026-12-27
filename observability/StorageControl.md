# Did the clock change, or did the queue fill up?

Suppose a stamp changes a measured quantity by one unit under a single update with eight storage slots. The effect is zero under two updates with two slots. These two observations fit both explanations below. Each entry is the difference between stamping and doing nothing.

| Example | Updates | Eight slots | Two slots |
|---|---:|---:|---:|
| Only timing matters | 1 | 1 | 1 |
| Only timing matters | 2 | 0 | 0 |
| Only capacity matters | 1 | 1 | 0 |
| Only capacity matters | 2 | 1 | 0 |

The observed diagonal gives a change of −1 in both examples. Holding capacity fixed gives −1 in the first example and zero in the second. These numbers are constructed. The [isolated contact pilot](../contact/PilotResults.md) had only one step size and no rendered frames. It cannot supply this comparison.

## What the metadata can rule out

For a timing comparison, freeze the queue policy, capacity, initial contents and externally imposed writes. To test both factors, collect a complete timing comparison at each capacity. Within a capacity subtract history B from A under each schedule, then subtract the first contrast from the second. Report both results before comparing them across capacities.

We attached invented storage records to the [two-shader fixture](MatchedViews.md). The [four-frame check](Quartet.md) and the two-shader comparison accepted each of four changes affecting the second schedule. Storage is outside their declared scope. The [additional reader](storage_control.py) rejected all four.

| Change | Why matching the other fields misses it |
|---|---|
| Change capacity with schedule | A genuine clock change can coincide with a different storage limit. |
| Move the final insertion by one second | The same contents can arrive at different times. |
| Insert an extra record on the finer schedule | A write per update changes traffic even at constant capacity. |
| Report the wrong evicted identifier | Occupancy alone does not identify what was lost. |

## Reproduce the check

Use the [existing plan format](MatchedViews.md) with an additional storage block. The clock uses integer seconds and excludes writes at the assessment time. The queue starts empty. Writes at equal times stay in listed order. IDs are unique within each branch.

```json
{
  "storage": {
    "capacities": [8, 2],
    "trace": "trace",
    "writes": [
      [[900, "trace"], [1200, "one"], [1800, "two"], [1800, "three"]],
      [[1200, "one"], [1800, "two"], [1800, "three"]]
    ]
  }
}
```

Pass one packet per planned capacity to `validate_storage(plan, packets)`. Each packet has `capacity`, `first` and `second`. The latter two are four-run lists for the shader roles. Each run's `storage` must report its capacity, ordered events as triples of time, inserted ID and evicted ID (null if none), and final residents from oldest to newest. The reader independently replays the declared FIFO and checks the event list and residents. Here only history A at capacity eight retains the trace.

The reader compares state and mask between shaders within each cell. A change across capacities can be a result. The constructed check accepts a change in film across capacities, keeps a dry visible point and flags incomplete views. A checked packet can still have visibility gaps.

Run `python3 observability/test_storage_control.py`. The [tests](test_storage_control.py) check all 256 assignments of capacity labels in the eight-run fixed-capacity example. Only the planned assignment passes. They also compare 90 queue examples with an independent suffix calculation. The [plan](StorageControlPlan.md) specifies the controls.

These records describe prescribed storage traffic. Real contact can itself generate writes. Record those separately as outcomes if actual contact is the variable under study. An omitted or false record shared by the plan and all runs can still escape detection. The checks cannot establish that an event happened, a mark was drawn or the physical surface recovered.
