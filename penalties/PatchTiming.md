# When a minute check misses a melt-time change

With nine bits for ice depth, the [minute replay](PatchReplay.md) found zero freeze-flag disagreements during thaw. Moving the observation time within the minute exposed disagreements on up to two branches with the continuous solver. At eight bits, the original three disagreements were the **largest** count among the 60 offsets. No disagreement at any integer second changed either packed shading input. A [controlled depth test](PatchReserve.md) finds the converse when hidden ice is clipped.

| Solver | Depth bits | Mean signed shift (s) | Mean absolute shift (s) | Largest absolute shift (s) | Branches at offset 0 | Minimum / mean / maximum over minute offsets |
|---|---:|---:|---:|---:|---:|---|
| Continuous | 8 | −0.532 | 1.786 | 3.748 | 3 | 0 / 0.633 / 3 |
| Continuous | 9 | −0.314 | 0.781 | 1.995 | 0 | 0 / 0.267 / 2 |
| Ten-second | 8 | −1.429 | 2.381 | 10 | 3 | 0 / 0.833 / 3 |
| Ten-second | 9 | −0.476 | 0.476 | 10 | 0 | 0 / 0.167 / 1 |

All 21 initially frozen branches melted within 184 minutes on both paths. Five liquid starts remained liquid. A negative shift means the decoded state melted earlier. With continuous warming, the time to zero heat is the initial ice depth divided by the positive warming rate. The ten-second recurrence first reports liquid at the next completion at or after that crossing.

For two melt times, the flags differ from the earlier crossing up to but excluding the later one. The [independent calculation](test_patch_timing.py) converts the integer seconds in that interval to residues modulo the observation spacing. Each distinct residue counts once per branch. We checked those counts against direct samples every 10, 30, 60 and 300 seconds at all integer offsets. With eight depth bits the continuous paths disagreed on 38 branch-seconds spread over 16 branches. The ten-second paths disagreed on 50 branch-seconds spread over five branches. The difference is specific to these training inputs and the held state between solver completions.

[Plan](PatchTimingPlan.md) · [Calculation](patch_timing.py) · [Results](patch-timing.txt)

Rows begin with solver step (0 for continuous) and depth width. Event summaries give liquid starts, initial flag changes, joint melts, jointly and singly censored branches, signed mean, absolute mean and peak absolute shift, disagreeing branch-seconds, those with any changed input and the union of affected branch indices. Offset rows give period, offset-zero count, minimum, mean and maximum. Melt rows give branch index, original seconds and decoded seconds.
