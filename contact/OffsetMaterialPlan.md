# Does a canceled depth offset still change the material contrast?

At seven seconds the [scalar helper discrepancy](WashTransferFailure.md) added 1/16 mm to both film depths. Subtracting the two depths hid the error everywhere. Does the same cancellation hold after evaluating a material? This retrospective diagnostic uses the known discrepancy. Freeze before comparing material outputs under this offset.

## Inputs and estimand

Use both event orders at seven seconds, stamp present and omitted on the same 221 unshifted sites. Use the published one-part vector replay for the baseline and the unchanged original scalar helper for the offset. Check every baseline against direct integer event arithmetic. Require exactly 1/16 mm more film on each offset branch, unchanged depth contrasts, and all inputs in [0,1]. Each branch uses its own positive-depth mask. Keep phase 100 and the original coordinates. No fitting, clipping of inputs, site exclusion or real-world claims.

For each material separately, subtract omitted from stamped at each site and subtract the baseline contrast from the offset contrast. Report RMS over all 221 sites, maximum norm, and counts above 10⁻¹² separately for scalar roughness and three-component unit normals. Use absolute value for roughness and Euclidean length for the normal difference. The vector contrast itself is never renormalized. Also report changed counts among sites with a dry omitted baseline and a wet stamped baseline. Give subgroup denominators and the full affected mask size. Require zero changes outside the ellipse to tolerance.

## Controls and decision

The primary criterion requires a majority of the stamped ellipse to change in both channels at the same sites, separately in both orders, for the frozen neural material. Report joint counts and retain misses. Provide the same comparisons for the analytic material and a linear control with fixed normal and roughness 0.09 + 0.42 × depth. The control must cancel to tolerance. Test the additional predictions that zero offset gives zero and reversing the offset negates the residual. The test addresses numerical cancellation, without a visibility claim.

Compare the analytic output against the independent scalar surface routine. Rebuild the neural input features and three layers using the frozen weights and an independent contraction. Check each component within 10⁻¹², finite outputs, unit normals and roughness range. Recompute all metrics by scalar summation and confirm threshold decisions with the independent implementation. Stop on disagreement. Report angles nowhere in this test because a difference of two normal contrasts need not be a unit direction.

Here “frozen neural” means fixed weights with the ordinary depth-conditioned `neural` evaluation. The separate `frozen` mode would fix the internal state and change the question. Use `reference` for analytic and `base` for the linear control. Require agreement of the per-site change flags, including the joint flag. Print magnitudes to twelve decimal places and decide before rounding.
