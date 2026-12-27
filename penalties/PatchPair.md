# A sixteen-bit snapshot can preserve the two shading inputs to one level

We rounded frozen depth and rime independently on uniform endpoint grids. Of 25 allocations using six through ten bits per coordinate, **8+8 and 9+7** were the shortest that kept both coverage and frost within one byte level for every input. Both therefore meet the [registered shading bound](PatchJoint.md). An independent sum of worst-case derivatives certifies neither allocation.

| Depth + rime bits | Coverage bound | Frost bound | Loose frost bound | Exact maximum errors in coverage, frost |
|---|---:|---:|---:|---|
| 7 + 8 | 1.928 | 1.511 | 1.706 | 2, 2 |
| 8 + 7 | 0.960 | 1.204 | 1.491 | 1, 2 |
| 8 + 8 | 0.960 | 0.888 | 1.063 | 1, 1 |
| 9 + 7 | 0.480 | 0.969 | 1.172 | 1, 1 |

Bounds are shown rounded upward to three decimals in byte units. These snapshots cost the same as storing the two output bytes exactly. Their appeal is that a decoder can recover approximate state coordinates. The guarantee concerns **current shading only**. Truncating depth at 1.6 mm discards the ice reserve that controls later melting. A [melt probe](PatchReset.md) tests the effect of much smaller errors below saturation.

## Why the tighter test works

Write S for saturated cubic smoothstep. Let a and b be half steps in depth divided by 1.6 mm and in rime respectively. For coverage, the largest rise over width w = 1.28a is centred at the steepest point and equals 255(1.5w − w³/2).

Frost is proportional to the product of rime and S. On a rectangle of side lengths a and b, monotonicity puts the largest difference at opposite corners. Shifting the rime interval up to end at one can only increase that difference. Thus the bound in frost levels is

    216.75 max [S(x+a) − (1−b) S(x)],  0 ≤ x ≤ 1−a.

The derivative divided by six is a(1−a) + (b−2a)x − bx². Use the positive root capped at the right endpoint. The looser bound 216.75(1.5a+b) allows the largest slope and largest value at once. Numerical maximization independently reproduced the tighter bound.

We enumerated every quantization cell by monotonicity. Lower ties belong to the cell. Excluded upper ties use the limit from below. The saturated outer plateaus are never half-integer byte values. Integer products stay below signed 64-bit limits even for ten bits per field. An independent floating-point traversal resolves near ties with fractions and checks a strictly interior failing input per unsuccessful allocation against the packer. Minimum width refers to this family and the two input bytes. A shading-only criterion may allow more error.

[Plan](PatchPairPlan.md) · [Computation](patch_pair.py) · [Verification](test_patch_pair.py) · [Results](patch-pair.txt)

Rows give depth and rime widths, coverage, coupled and loose frost bounds, then exact peak coverage and frost errors. A failure adds depth and rime indices, corner sign, channel (0 coverage, 1 frost) and error. A dash indicates success.
