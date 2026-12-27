# Shading can change before any ice flag does

In the [training restart](PatchReplay.md), the ice flag sometimes disagreed while shading stayed identical. We tested the converse with constructed starts. For fully rimed ice, replacing **1.61 mm with 1.60 mm** changed roughness by two levels on all 26 thaw rows on each material. On **24 of the 26 rows** the two paths never differed in their frozen status at a sampled minute. On the other two the shading difference came first. Both solvers gave those counts.

| Starting depth (mm) | Thaw rows with a different ice flag | Rows over one shading level at rime 0 / 0.5 / 1 |
|---|---:|---|
| 1.60 | 0 | 0 / 0 / 0 |
| 1.61 | 2 | 0 / 0 / 26 |
| 1.70 | 26 | 12 / 26 / 26 |
| 2.00 | 26 | 26 / 26 / 26 |
| 3.20 | 26 | 26 / 26 / 26 |
| 4.80 | 26 | 26 / 26 / 26 |

All pairs had identical coverage and frost bytes at save. Each comparison holds starting rime fixed and replaces only depth. The table counts rows at least once across 184 minute samples, four phases and 16 centres. Repeated weather inputs are retained. The counts agree across materials and solvers, but timing can differ. For 1.61 mm at full rime, the first shading violation occurred at minute seven in continuous replay and minute six in the ten-second recurrence.

In the cold control, both depths stay in the saturated region. The rime equations follow the same path and every measured byte and flag agrees. The underlying ice depths can still differ. A [forecast-dependent cap](PatchCap.md) quantifies how much depth the thaw requires. During thaw the shallower branch leaves saturation earlier and the same rime can contribute different frost signals before either branch melts.

These are controlled alternatives using synthetic training forcings. None of the original starts in that fixture reached 1.6 mm. The comparisons establish a failure mode of clipping, without estimating its frequency.

[Plan](PatchReservePlan.md) · [Calculation](patch_reserve.py) · [Scalar check](test_patch_reserve.py) · [Results](patch-reserve.txt)

Rows give weather, solver step in seconds (0 for continuous), rime, depth, count with a flag mismatch, count over one input level, peak coverage and frost gaps. The following seven entries per material (neural then analytic) give count over one shading level, peak roughness and component gaps, first minute and branch (−1 if absent), then counts preceding a later flag mismatch and occurring without any sampled flag mismatch.
