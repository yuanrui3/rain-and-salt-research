# Which one-byte errors can occur together?

Allowing coverage and frost to rise together by one byte produced a two-byte roughness difference on **140 to 325 of 55,335 edges** per phase and material in the unrestricted rectangle. **None** of the 19,991 rising edges with two realizable endpoints did so. The apparent exceptions all involve at least one code pair that the synthetic packer cannot emit.

| Change in coverage, frost | All edges | Both endpoints admitted | Admitted edges over one shading byte |
|---|---:|---:|---:|
| +1, 0 | 55,590 | 20,071 | 0 |
| +1, +1 | 55,335 | 19,991 | 0 |
| +1, −1 | 55,335 | 19,816 | 0 |
| 0, +1 | 55,552 | 20,033 | 0 |

Counts are per phase and material. Each edge compares 16 sites. Only the rising diagonal ever failed in the full rectangle. Across all admissible comparisons the largest raw differences were below 0.780797 roughness levels and 0.096979 normal-component levels. Both rounded maxima reached one. The result covers either ordering since the errors are absolute.

**Why the domain matters.** Low coverage constrains the thickness available for frost. At a fixed coverage byte below saturation, invert its upper rounding threshold to obtain a depth supremum. The maximum frost fraction increases with depth, so setting rime to one there gives a supremum for the frost signal. No supremum fell on a rounding threshold within 1e−9 byte. Saturated coverage admits the full frost range. Varying rime down to zero fills all lower codes. Independently inverting the minimum depth for each frost byte gives the same set. The check constructs interior depth and rime values for every admitted pair and runs the actual synthetic packer. A second traversal uses scalar material waves.

This is a finite bound on the registered patch at four phases. It applies if both states are packed from admissible inputs and each channel changes by at most one. A decoder that edits bytes independently can leave this set. A [state quantizer](PatchPair.md) gives two sixteen-bit allocations that stay within the one-level bound. The test does not establish that any edge occurs during a particular weather history or that one byte is invisible.

[Plan](PatchJointPlan.md) · [Enumeration](patch_joint.py) · [Independent check](test_patch_joint.py) · [Results](patch-joint.txt)

Rows list material, phase, coverage and frost increments, domain, edge count, edges exceeding one byte anywhere, maximum rounded roughness and component changes, then their unrounded counterparts in byte units.
