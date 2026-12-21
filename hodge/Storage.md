# What does a 214-byte result mean for storage?

**The comparison depends on the layout.** On the [synthetic stamp](Results.md), the three equal-size codes used 214 bytes each to represent a change of slope on a 17 by 13 patch. Compare that with the payload of a two-channel BC5 texture. For one patch per padded rectangle the difference is 106 bytes. If patches can share blocks in a tightly packed atlas, it shrinks to seven bytes. Neither difference is an estimate of installed game size.

## Where the bytes go

| Layout for one patch | Bytes | Calculation |
|---|---:|---|
| Published Direct, Cosine or Split | 214 | 412 coefficients at four bits plus two four-byte peaks |
| Direct if both components are explicit at every site | 229 | 442 values at four bits plus two four-byte peaks |
| BC5, one independently block-aligned rectangle | 320 | Five by four blocks at 16 bytes per block |
| BC5, four by four patches packed without gaps | 221 | 68 by 52 texels, 221 blocks averaged across 16 patches |
| BC5, same atlas with a one-texel border around each patch | 285 | 76 by 60 texels, 285 blocks averaged across 16 patches |

The 17 by 13 grid has 221 sites but only 16 × 13 east edges and 17 × 12 north edges. The tested mark misses the boundary, so the [specified decoder](Plan.md) can supply the missing 30 components as zeros. In Direct this saves 15 bytes before the eight bytes of peak values. If those 30 components must be explicit, that simple four-bit layout is eight bytes **larger** than the densely packed BC5 example. This alternative count is arithmetic only. It does not change the existing encoders.

[Microsoft’s BC5 specification](https://learn.microsoft.com/en-us/windows/win32/direct3d10/d3d10-graphics-programming-guide-resources-block-compression#bc5) gives the block dimensions and payload. The table assumes both slope components fit a shared known range with no per-patch metadata for BC5. Neighbours can share a block in the dense atlas. That can change the available precision and the cost of updating a patch. The border example shows how the count changes with one possible sampling layout. No border width is recommended here.

## What remains to be compared

None of the BC5 rows measures distortion. The [separate texture experiment](../texture/Plan.md) used a third channel for roughness, its own scaling values and a different grid. Its scores cannot supply this missing comparison. All counts here omit the base surface, mip levels, offsets, allocation alignment, update traffic and decoder cost. A stored patch and a texture that supports local sampling can have different costs even at the same byte count.

[Munkberg et al.](https://fileadmin.cs.lth.se/graphics/research/papers/2007/tightframe/shapenormal.pdf#page=1) emphasized the distribution of normal errors and rendered appearance alongside aggregate accuracy. A practical comparison would hold the input slope range, support, lighting, decoder precision and sampling positions fixed. Report local angular errors, errors in the change after the action, rendered differences and the bytes touched by a local read or update. Include the cost of accessing any shared inputs.

Run `python -B hodge/test_storage_layout.py` to count sampled blocks by their integer addresses and check the arithmetic against the [original stream sizes](scores.txt).
