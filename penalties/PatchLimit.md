# Short subdivision checks can miss a different limiting law

The [per-call product](PatchTaper.md) gave identical rounded results at 1, 2, 10 and 60 calls per hour. Refining the same two events further changed the output at every tested width. Even at 983,040 calls per hour the product had not reached its limiting bytes on all 4,160 pairs.

| Width (mm) | First changed calls/hour in doubling series | Maximum change from 60 calls | Pairs off limit at 60 | Pairs off limit at 983,040 | Final maximum gap from limit |
|---|---:|---:|---:|---:|---:|
| 0.001 | 3,840 | 16 | 127 | 63 | 38 |
| 0.005 | 480 | 45 | 357 | 57 | 9 |
| 0.020 | 120 | 53 | 1,183 | 67 | 49 |

**Why a different limit appears.** Splitting a call keeps its smallest depth in at least one child. Every additional factor lies in [0,1], so nested refinement cannot increase the product. If the minimum is nonpositive, the product is zero. If it is at least the taper width, every factor is one. For a minimum strictly inside the band, continuity gives an interval of positive duration on which every factor is bounded above by some fixed number below one. The number of calls inside that interval grows without bound. Their product tends to zero. The result is a step at the upper edge of the band, multiplied by the ordinary surviving amplitude.

Evaluating once at the running minimum instead gives a strictly intermediate factor inside the band at every resolution. There is no reason for the two limits to coincide. An [integral bound](PatchRate.md) estimates when the repeated product reaches its limiting byte. These tests isolate the effect of repeatedly applying a deliberately incorrect update.

[Plan](PatchLimitPlan.md) · [Calculation](patch_limit.py) · [Direct check](test_patch_limit.py) · [Results](patch-limit.txt)

Rows give width, calls per hour, count changed since the preceding row of that width, maximum change from 60 calls, count and maximum gap against the intended rule, count and maximum gap against the limiting step, and maximum unrounded gap against the step. The direct check visits all pairs at 60 and 240 calls and the specified near-edge witnesses at the final resolution.
