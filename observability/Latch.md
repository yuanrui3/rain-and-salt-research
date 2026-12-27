# When can a few samples confirm a planned press?

In the [execution fixture](Dispatch.md) the planned input is on during seconds 2 and 3. If exactly one press is guaranteed, observing **off, on, on, off** at seconds 1 through 4 fixes both edges. If a second press is possible, those same readings cannot exclude a brief extra press at second 8.

An independent measurement of the total time pressed changes the problem. If it reads two seconds, observing the input on at 2 and 3 accounts for the entire duration. This works even with a second press allowed. Losing one of the two observations removes that guarantee.

## Minimum number of fixed observation times

Each entry gives the minimum count with the number of equally small schedules in parentheses. A loss means that any one scheduled reading may be absent and the observer knows which one.

| Required distinction | No duration | No duration, one loss | Exact duration | Exact duration, one loss |
|---|---:|---:|---:|---:|
| Confirm the plan assuming one press | 4 (1) | Impossible | 2 (3) | 4 (1) |
| Identify any single press with a common schedule | 11 (1) | Impossible | 10 (11) | 11 (1) |
| Confirm the plan allowing a second press | 11 (1) | Impossible | 2 (1) | 11 (1) |

We used integer command times from 0 through 11, with the lift strictly after the press. Observations follow commands at the same time. All histories are off at 11 and 12, leaving eleven informative ticks. The first two rows use 66 histories. The third includes 495 additional histories with four ordered edges.

## Why a single missing observation matters

Two histories can be separated after one loss exactly when they disagree at two or more sampled ticks. With no duration measurement, extending the planned press one tick earlier changes just the reading at 1. Losing it defeats even a complete schedule.

With exact duration and a single press, sliding the two-second press one tick earlier changes readings at 1 and 3. Sliding it one tick later changes 2 and 4. Tolerating one loss forces all four times. For a shift of two ticks or more, both planned on-ticks change, so these four suffice.

Allowing a second press makes it possible to move one of the two on-ticks to any other unpressed informative tick and keep the same duration. Each such pair of changed ticks must be sampled to withstand one loss. Together they cover all eleven. This also explains the common schedule bound using single-tick presses at any two positions. With exact duration and no loss, one omitted tick can always be reconstructed by subtracting the observed count from the total.

The [mask search](latch.py) compared disagreements against all 4,096 fixed schedules. An [independent check](test_latch.py) enumerated Boolean strings, projected them onto each schedule and checked every single deletion. Both agreed on the full set of qualifying schedules in every case.

[Plan](LatchPlan.md) · [Output](latch.txt). Run `python -B observability/test_latch.py`. Output gives case, duration flag, allowed losses, minimum count, number of minimizing schedules and first such tuple in lexicographic order, or a conflicting pair of edge tuples.

These are exact bounds for trusted binary samples in this invented model. A planned duration provides no independent observation. None of these samples measures physical contact, pressure or surface response.
