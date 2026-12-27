# Keeping the ice flag costs one more bit on this depth grid

We tested a single restart record across 11,017 initial ice depths spaced one micrometre apart from 1.600 to 12.616 mm. All start above or at shading saturation. Under 26 thaw rows and 26 cold controls, allowing a one-level difference in both shading inputs required **11 bits**. Also requiring the ice flag to agree at every minute raised the minimum to **12 bits**. Uniform spacing required 14 bits for that combined task.

| Required agreement | Minimum representatives | Fixed bits | First passing uniform width |
|---|---:|---:|---:|
| Both input bytes exactly | 10,545 | 14 | 14 |
| Both inputs within one | 1,483 | 11 | 11 |
| Ice flag alone exactly | 1,777 | 11 | 14 |
| Both inputs and flag exactly | 10,545 | 14 | 14 |
| Inputs within one and flag exactly | 2,464 | 12 | 14 |

The same representatives must work across the continuous law and ten-second recurrence, each of three starting rime values and every sampled minute through 184. The decoder knows rime and restarts from a depth on the grid. The cold-only control needs just one representative because every branch stays saturated and frozen. Uniform tests start at one bit and round both centre placement and assignment ties upward.

## Why a forward scan gives the minimum

Under these forcings the flag and the two input bytes never decrease as starting depth increases at fixed observation time. Deeper ice that stays frozen follows the same rime history as shallower ice that stays frozen. On a thaw row any already melted branch has zero frost and coverage. The cold rows stay saturated. Each acceptable set of representative indices is therefore an interval, and its endpoints cannot move left as the input moves right.

Write R(i) for the last index compatible with i. Start with the first uncovered index i and choose R(i) as the representative. It covers through R(R(i)) by symmetry. Any representative covering i must be at most R(i), so cannot cover farther right. Replacing it by the greedy choice and repeating on the remaining suffix proves optimality even if assignments need not be contiguous.

The computation inverts the byte thresholds and tracks which pairs cross too many boundaries. The [independent check](test_patch_range.py) samples every grid depth in each active transition region, verifies the resulting intervals and solves from the opposite end.

This counts a depth index only. A [byte-level comparison](PatchCodec.md) includes the lookup tables. It excludes the shared table, rime, stored forcing and computation. The [depth cap](PatchCap.md) comes from the same synthetic weather envelope. No continuous-depth guarantee, field storage saving or unseen-weather accuracy follows.

[Plan](PatchRangePlan.md) · [Calculation](patch_range.py) · [Results](patch-range.txt)

Rows give weather set, solver step, starting rime, criterion, minimum count, fixed width and first passing uniform width. Joint rows combine both solvers and all three rime settings.
