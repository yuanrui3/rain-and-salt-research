# Does the two-byte result survive bilinear sampling?

The [pointwise comparison](OffsetSlopeResults.md) used a known slope limit. It did not separate the effect of the coordinate system from the benefit of restricting the range. This retrospective follow-up tests both explanations with equal two-byte payloads. Freeze before scoring any filtered material.

## Fixed sampling and alternatives

Reuse the [seven-second branches](OffsetMaterialPlan.md), both evaluators, controls, orders and the [lamp cone](OffsetLightPlan.md). Use every one of the 16 × 12 interior cells of the 17 × 13 grid. For each cell sample all four combinations of 1/4 and 3/4 along each axis relative to its lower corner. Use all 768 locations including cells outside the stamp. No padding, wrapping, mipmaps, adaptive ranges, refits or sample exclusions.

Compare three encodings of each branch direction n. All round to nearest with exact half ties away from zero, computed from exact binary64 ratios, using signed integers −127 through 127. Store each signed value plus 127 and reserve 255.

* S encodes 508 times (n_x/n_z, n_y/n_z), the original bounded slopes.
* X encodes 508 times (n_x,n_y), bounded transverse components.
* U encodes 127 times (n_x,n_y), full-range transverse components.

Verify all inputs have positive z and satisfy the previous slope limit within numerical tolerance. Decode each stored pair by removing the bias and dividing by its scale. Bilinearly interpolate the two coordinates, then lift S by normalizing (x,y,1) and X and U by (x,y,√(1−x²−y²)). Stop on invalid radicals or directions. No clamping or filtering after taking contrasts.

The continuous target interpolates the three original unit components and normalizes the result for each branch separately. This fixes one conventional reference. It does not estimate radiance averaged over a physical pixel. As controls, interpolate unrounded slope pairs and unrounded transverse pairs with the corresponding lifts. For each format split the total error vector into interpolation error (unrounded lift minus reference) and storage error (rounded lift minus unrounded lift), using the same four-branch contrast throughout.

## Tests and decision

Report diffuse RMS for the reference signal, total error, interpolation error and storage error per material, order and format. Give the signed cross term twice the lamp-weighted inner product between interpolation and storage errors, averaged across sites. Check that the sum of squared component RMS values plus that cross term recovers squared total RMS within 10⁻¹². Require identical unrounded X and U results and exact zero linear contrasts. Report all values to twelve decimal places, deciding before rounding.

The primary criterion requires S total RMS error to fall below both the reference RMS signal and U total RMS error by more than 10⁻¹² in each neural order. Separately report S versus X with ties within 10⁻¹². A win over U alone cannot establish that slope coordinates helped. Keep failures, both evaluators and any disagreements. No device, speed or visibility inference.

Check analytic moments against eight-lamp clamped branch quadrature as in the lighting protocol, enforcing the same front-light and RMS tolerances. Cross-check interpolation against scalar integer weights (9,3,3,1) divided by 16 in the appropriate corner order. Verify every sample coordinate by the affine grid test, compare S words to the published codec and recheck X and U with independent integer arithmetic. Require no contrast in cells with no stamped corner. Report affected cell count from the original mask and the minimum branch lighting margin. Stop on validation failure.
