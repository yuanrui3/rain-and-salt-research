# Audit one proposed table before using it

The [segment reader](audit_segment.py) accepts an optional fixed grid. This checks whether a proposed resampling method would need a model message logged after the target tick. It does not assume a table was actually created with that method.

In a compatible openpilot environment, confirm the camera roles independently. Use a trusted local full segment and a schedule fixed independently of its outcomes. For example, these are the synthetic test's start time, step in nanoseconds and number of ticks.

```sh
python3 -B audit_segment.py --narrow-main-wide-extra --grid-ns 2995000000 5000000 73 /path/to/rlog.zst
```

Replace all three grid values together for another schedule. Use the same clock as the main capture ends. The example starts 5 ms before the first invented capture and will generally fall outside another segment. Only positive integers are accepted. The local check limits a schedule to one million ticks. Omitting the option leaves the existing output unchanged. The separate `--exposures` option can be combined with it.

Read `grid.coverage` first. In the [irregular example](GridAudit.md), 43 of 73 ticks have continuous capture support. On 15 of those ticks the current run has no available model output yet. The latest-available rule therefore has 28 rows. A rule with a larger denominator may be using later data. The method counters include row count, distinct contributing frames, rows using a capture later than the target, rows with unavailable inputs at the declared issue time, and maximum wait in nanoseconds after the target.

The source is decoded once. The [ordered replay](bridge.py) produces one point or gap per model message. We set the first unused slot past the end of the trace so the reader need not allocate one-second windows across long recording gaps. The [aggregate evaluator](grid_audit.py) preserves the full schedule, checks segment and ordinal continuity and keeps gaps separate from supported ticks. The support mask is retrospective. Do not feed it into predictions.

Run `python3 -IB test_grid_reader.py` here. The [injected tests](test_grid_reader.py) cover all four combinations of the two options, invalid schedules, a late warning, an unavailable camera pair and an entirely unsupported schedule. The [plan](GridReaderPlan.md) predates this integration. An initial test imported the clock unit under the wrong name and stopped before evaluation. After correcting the import, all cases passed. Native reader agreement remains untested. No drive, inference or glass labels enter the check.
