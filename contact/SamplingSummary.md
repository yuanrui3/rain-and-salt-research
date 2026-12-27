# What can a reader reproduce without the contact logs?

The [reported totals](PilotResults.md) and **one reported 9 ms sampling phase** determine every loaded tick in the pilot. Adding the two published clearance timings suffices to reconstruct every row of the [sampling table](SamplingResults.md). This checks consistency of the reports. It cannot independently establish that the solver produced those observations.

## Counting the missing loads

The first and last loaded ticks were 554 and 1499. This inclusive interval has 946 ticks, of which 843 carried load. Exactly 103 were unloaded.

One phase observed load at 556 and 565, then no further load. Its samples from 574 through 1492 in steps of nine already account for

    1 + floor((1499 − 574) / 9) = 103

unloaded ticks inside the interval. That exhausts the allowance. Every other tick in the interval must have carried load. There is no need to assume that the underlying dynamics are periodic.

The total alone would leave many alternatives. Move the first interruption from 574 to 575. The endpoints, load count, number of interruptions and sustained clearance stay fixed. Yet the same 9 ms phase would now observe load at 574. The additional sample report rules this history out.

## Which information about clearance is needed?

The [sample reader](sampling.py) ignores every observation before the first sampled load. Its first subsequent clear sample on the 1 ms clock was at 1507, as the exact estimate for spacing one shows. Independently, the pilot reports sustained clearance from 1507 through the final tick 3999. Together those statements rule out earlier clear samples after loading and later interruptions. A sustained suffix alone would not rule out a brief earlier clearance.

For spacing k and phase p the first clear observation after loading is therefore 1507 + ((p − 1507) mod k), provided loading was sampled. All tested phases captured load and have room for two more clear observations. The three-sample rule reports the same timestamp retrospectively. It needs another 2k milliseconds to confirm it.

The [integer calculation](sampling_summary.py) finds the first and last sampled loads in each phase. A sampled gap between them counts as an interruption. Otherwise the next sample after the final sampled load is the first unloaded observation. At 9 ms the exceptional phase ends its observed load at 565. The next observation at 574 is unloaded, but the reader never sees load again. This explains how the release estimate can be 933 ms early while the interruption count is zero.

## Limits of the reconstruction

The [checks](test_sampling_summary.py) compare all 144 phases against two constructed histories that disagree about clearance before loading. They also test a miss and the changed interruption above. A separate check feeds the two constructed histories to the [window encoder](Windows.md). This verifies the reported event statistics without recovering the original pre-load geometry.

Each tick represents a numerical interval. No force magnitude, continuous release time, camera observation or visible lifetime follows from this reconstruction. The [retrospective design](SamplingSummaryPlan.md) uses already published facts. The window check was added after the sampling calculation.

Run `python3 contact/test_sampling_summary.py` from the repository root.
