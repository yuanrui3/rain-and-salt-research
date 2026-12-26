# Can a dense summary replace sparse contact snapshots for five event statistics?

This is a retrospective implementation check on the [isolated pilot](PilotResults.md). We already know the dense event times and the [snapshot failures](SamplingResults.md). The [merge rule](Windows.md) predicts exact agreement for every partition. The question is whether the implementation and record reader satisfy that prediction.

## Fixed comparison

Recheck both pinned manifests and their entries before reading the archived tick records. Use all four runs and require ticks 0 through 3999 once each in order per run. Use the [original contact definitions](PilotPlan.md) on unrounded measurements. Check that the load flag agrees with the manifold, gap and reaction rule. Map loaded to L, clearance to C and other validated ticks to U. Reject missing or inconsistent observations. No new simulation.

Use the same periods as the snapshot study, 1, 8, 9, 10, 16, 17, 33 and 50 ticks. For each period k and phase p from 0 through k−1, cut the dense stream immediately before ticks congruent to p modulo k. Include both partial edge windows when present. Each tick must occur exactly once. Combine in time order using both a left fold and a balanced binary tree. Preserve odd unpaired windows at each level.

Require both merges to recover all five dense statistics exactly for every partition. Report first and last load, number of loaded intervals, count of nonempty unloaded gaps between runs of load, and first sustained clearance at or after tick 1500 through the fixed horizon. Misses have no load or release timestamps and zero counts. Check the reference independently by listing loaded indices, counting adjacent index differences larger than one, and searching backward for the last nonclear tick. Also require the full merged summary to equal the direct one-window summary, including the boundaries and suffix. Report partitions checked by run and retain discrepancies. Capacities are controls, not replicates.

A pass checks preservation of those events when the dense observations are available at the encoder. It does not test inference from missing ticks, real-time release detection, force integration, physical recovery, retention or storage efficiency. Raw logs stay private. The public tests cover invented streams only.
