# Does smaller input drift guarantee smaller material drift?

The [curvature argument](../penalties/Curvature.md), storm comparisons and frozen materials are known. Test mathematical guarantees separately from constructed failures. Use the neural and reference modes separately at phase 100, the same 16 registered sites and coverage 1. Report RMS vector drift of unit normals and RMS scalar drift of roughness separately. Probe integer frost codes from 0 through 217 divided by 255, the envelope up to the rounded maximum 0.85. No new storms, fitting or physical reachability assumption.

For every k ≥ 1 and i ≥ 0 with i + 2k ≤ 217, dry and wet early codes are i and i+k. In A both increase by k. Compare two alternatives with identical early values.

* In B the dry value stays fixed and the wet value increases by one.
* In C the dry value increases by k and the wet value by k−1.

Absolute input contrast drift is zero for A and one code for either alternative. For each material, channel and comparison count gaps in RMS drift (A minus alternative) above 10⁻¹² as strict reversals, below −10⁻¹² as agreements and the rest as ties. Report the earliest reversal in lexicographic (k,i) order and the largest gap including its coordinates. Use the first (k,i) within 10⁻¹² of the largest gap. Preserve negatives.

Recompute by changes in weather contrasts versus differences of schedule increments with batch and individual-code material evaluation. Require agreement within 10⁻¹⁰ on all scores and identical classifications. Check a positive affine response, a constant response and a branch-dependent coverage example. Withhold comparisons failing these checks. The probes do not measure frequency, error, perceptibility or weather dynamics.