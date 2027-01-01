# How many rows are usable when a recording has gaps?

In an invented replay with a missing camera image and a model configuration change, **43 of 73 scheduled ticks** had continuous capture support. Only **28** of those ticks already had a logged model output from the same run. The other 15 were early in one of three runs. Borrowing a result from an earlier run would conceal the gap.

## Counting the denominator

The manufactured capture ends in milliseconds relative to the first are 0, 50, 110, 160, 210, 250, 300 and 350. The 160 ms prediction lacks a camera pair. The configuration changes at 300 ms. The three supported intervals are therefore [0, 110], [210, 250] and [300, 350]. A 5 ms table from −5 through 355 ms includes 23 + 9 + 11 supported ticks. Two fall outside, 19 touch or bracket the missing pair and nine lie between configurations. A 25 ms reporting delay leaves the first five ticks per run without a result.

| Selection | Rows | Distinct contributing outputs | Capture after target | Inputs unavailable at issue | Longest wait after target |
|---|---:|---:|---:|---:|---:|
| Latest available | 28 | 4 | 0 | 0 | 0 ms |
| Latest capture | 43 | 7 | 0 | 23 | 25 ms |
| Nearest capture | 43 | 7 | 16 | 39 | 50 ms |
| Linear | 43 | 7 | 36 | 43 | 80 ms |
| Linear, held for inputs | 43 | 7 | 36 | 0 | 80 ms |

The longest wait occurs 5 ms after the 50 ms capture. Linear interpolation needs the output corresponding to 110 ms, which is logged at 135 ms. Waiting until then makes retrospective interpolation valid for that target. It does not create an estimate available at 55 ms.

## Using the check

Call [summarize](grid_audit.py) with a complete ordered trace of points and gaps from [one replay](bridge.py), a fixed first tick, a positive step in nanoseconds and a positive tick count. Preserve every model point including gaps. A point is a model output with a main camera capture time and a recorded model message time. The check reads no output values. It counts the inputs required by each [conversion rule](Resample.md) and returns aggregate counters. The latest-available method has a smaller denominator whenever a supported run has not produced a message yet.

Use this only for retrospective evaluation. Determining continuous support can require a future record. Do not give that mask to a predictor. Verify segment completeness externally, since the trace cannot reveal a missing suffix. The evaluator checks ordinal continuity and main clock cadence, and relies on the original replay for both camera identities and run boundaries. A recorded message is only a proxy for availability.

Run `python3 -IB test_grid_audit.py` here. The [independent checks](test_grid_audit.py) include exhaustive selection in three hand-specified ranges, the 40 regular clocks, unchanged counts after a value mutation, and one-nanosecond boundary controls. See the [plan](GridAuditPlan.md). All examples are synthetic. They give no estimate of actual device latency or model accuracy.
