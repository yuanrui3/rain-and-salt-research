# One second of timing uncertainty changes the depth budget

When a single depth dictionary must serve both solvers, the [three-micrometre rule](PatchGuard.md) and exact minute flags need 2,556 representatives. Requiring the same flags one second before and after each minute raises that count to **5,326**. Twelve bits no longer suffice. Thirteen bits cover offsets through four seconds. At five seconds the minimum rises to 8,247, or 55 more than fit.

| Allowed integer offsets | Continuous | Held ten-second | Common dictionary |
|---|---:|---:|---:|
| Exact minute | 2,556 | 2,556 | 2,556 |
| Within 1 s | 4,577 | 3,649 | 5,326 |
| Within 30 s | 9,645 | 6,713 | 9,645 |

For continuous replay alone, 13 bits suffice through five seconds. With held ten-second steps, 12 bits suffice through nine seconds and 13 through all 30. One second before a minute observes the previous completed step. One second after still sees the minute state. Combining solvers adds thresholds even though the displacement constraint stays fixed.

We included every permitted integer time in the 184-minute horizon, with truncated windows at its endpoints. A pair of adjacent depths must be separated once a permitted time distinguishes their frozen status on any event. Within each remaining interval a representative covers at most seven consecutive depth values. The [independent check](test_patch_jitter.py) intersects adjacent melt-time intervals with the windows, constructs a matching cover and verifies a lower bound using points seven grid positions apart. It also checks the reported new cuts with the actual solver.

Each radius permits a newly optimized dictionary. The calculation does not estimate the frequency of offset errors, or claim the same label width outside this synthetic depth and forcing grid.

[Plan](PatchJitterPlan.md) · [Calculation](patch_jitter.py) · [Results](patch-jitter.txt)

Rows list solver set, radius, flag regions, representatives and bits. At width increases the last fields identify one newly required boundary by its deeper index, observation second, solver step and event. Elsewhere these fields are −1. Last rows give the largest radii fitting 12 and 13 bits. A [timing test](PatchSlack.md) instead bounds the displacement of the melt itself.
