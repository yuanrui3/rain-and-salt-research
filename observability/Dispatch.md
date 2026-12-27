# Was the press applied at the planned time?

In the [contact fixture](ContactJoin.md), the plan requests a press at second 2 and a lift at second 4. If a solver instead applies those commands at 3 and 5, the input remains on for the same two seconds. At seconds 0, 6 and 12 the input is off in both cases. The update schedule, submitted commands and final input state cannot distinguish those executions.

We added a separate record of **commands consumed before each interval**. The record says when the input switched on or off. Whether an object actually contacted a surface still needs the physical witness.

## What distinguishable timing requires

We enumerated all 66 integer pairs of press and lift times from 0 through 11 with the press strictly earlier. We checked a single update ending at 12 and two updates ending at 6 and 12. Counts include the planned pair.

| Requirement | One update | Two updates |
|---|---:|---:|
| Ends unpressed after two seconds pressed | 10 | 10 |
| Also off at 0, 6 and 12 | 7 | 7 |
| Matches the planned command times | 1 | 1 |
| Matches the input state in all twelve one-second intervals | 1 | 1 |

The seven sparse matches start at 1, 2, 3, 4, 7, 8 or 9. We observe the state after commands at each integer time. A press exactly at 6 is therefore visible in the sparse sample. A lift at 6 leaves the input off there. The one-second check works for this restricted set of distinct integer command times. It cannot rule out two compensating changes within a second.

## Checks on invented records

The [execution reader](dispatch.py) requires one stream per run. Every span identifies the requested update by zero-based index and covers a half-open interval. It lists the commands applied at its start in order and the resulting Boolean input. Spans cover each requested update exactly. A command on the boundary belongs to the update that starts there. The test includes updates ending at 2, 4 and 12 to exercise this convention.

| Test group | Cases | Original join accepts | Execution check accepts | Both accept |
|---|---:|---:|---:|---:|
| Original, subdivided or reordered streams | 3 | 3 | 3 | 3 |
| Invalid execution record only | 12 | 12 | 0 | 0 |
| Hit without reported pressure | 1 | 0 | 1 | 0 |

The original join never receives the added execution records. The new check cannot tell whether an instrument truthfully logged the consumed input. Both checks can succeed while a camera observation is unavailable. No solver or image renderer ran in this experiment.

[Plan](DispatchPlan.md) · [Invented records](dispatch_fixture.py) · [Tests](test_dispatch.py) · [Output](dispatch.txt)

Run `python -B observability/test_dispatch.py`. The schedule rows list schedule index, candidate count, duration and final-state matches, sparse matches among those, exact command matches, dense matches, execution acceptances and disagreements with the dense check. The other rows list the three acceptance flags in table order.

[Minimum sampling schedules](Latch.md) quantify how much can be recovered if only some input states are recorded.
