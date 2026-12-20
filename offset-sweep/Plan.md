# Does the eight-bit result survive moving the rounding threshold?

With the standard nearest-byte rule, earlier [synthetic storm results](../penalties/Path.md) showed higher RMS drift in the predicted frost contrast, roughness and normal under a larger interaction penalty. A [small synthetic check](../penalties/Shared.md) showed that changing the rounding rule can change a comparison. We now ask how much of the offset range gives each ordering in the original 164 pairs.

## Fixed scope

This is retrospective. Reuse the same two [out-of-fold predictions](../penalties/Plan.md), with no retraining choices or new evaluation groups. Keep wet and dry histories, both schedules, all pairs, fixed reference coverage and the same neural material at all 16 sites. Repeat with the previously identified pair 30 omitted only from scoring. No offset may be selected to replace the established half-up result.

Change only the predicted frost code. For raw frost in code units x, use floor(x + u) for 0 ≤ u < 1. Use **one common offset** for all cells, histories, schedules, fits and pairs. Leave reference coverage and network weights unchanged. The uniform fraction of this interval measures sensitivity to a convention. It is not an estimated probability for a player, sensor or rounding implementation.

## Numerical convention and interval guarantee

For reproducible interval lengths round x to the nearest millionth of a code first, with exact halves upward. Apply the rule to the exact binary floating point value of x computed as 255 times the [continuous input](../penalties/stages.py). Use integer cut points in millionths and group equal jumps before making any comparison. Require every half-up output code to match the released material interface. If any differ, stop and report the discrepancy without changing the grid.

For a cell, moving x to its rounded counterpart moves the threshold over a set of offsets of length at most half a millionth. This holds at integer boundaries too, by monotonicity and the identity that the integral of floor(x + u) is x. Outside the union of these sets **all** predictions agree with their unsnapped versions. Therefore every reported offset fraction differs by at most 8 × 164 / 2,000,000 = 0.000656 for the full set or 0.000652 for the omission. This is a bound relative to the original binary inputs, separate from cross-platform variation or uncertainty in the data.

## Measures and decision

For each interval subtract dry-first from wet-first and then early from late. Report RMS over pairs for frost divided by 255 before the mask. For roughness and normal, average over pairs and sites, summing the squared vector components for the latter. At each offset subtract the lower-weight RMS from the higher-weight RMS. Use the existing absolute tie tolerance 10⁻⁹ on each RMS difference.

For each subset and channel report the half-up difference, smallest and largest differences, the fraction above tolerance, tied or below, and the uniform mean of the signed RMS difference. Also report the fractions with all three differences positive together and all three negative together. In the primary comparison use all pairs. Call a reversal robust to the grid only if the negative fraction exceeds its stated union bound. Call a positive majority robust only if the positive fraction minus that bound exceeds 1/2. Apply the same rules to joint outcomes. Preserve ties and distinguish a majority from agreement everywhere. Do not claim that rounding is the cause of the original result.

## Verification before interpretation

Compare interval jumps and left-inclusive boundary decisions with a direct implementation on synthetic records. Check the union bound at and near integers. On the published predictions, compare the codes at every left endpoint and midpoint with direct rounding. Recalculate all three RMS values independently for each interval by accumulating only the changed pairs, checking the difference against direct scoring to 10⁻¹². Require identical signs including ties. Verify unmasked mean squared code drift under uniform u by the [analytic variance identity](../penalties/threshold.py) on each record and in aggregate. Match both published half-up RMS scores in every channel and subset to 10⁻¹⁰. Stop on disagreement.

Run `python -B offset-sweep/test_offsets.py` from the repository root for synthetic checks. Publish this design before evaluating new offset outcomes.
