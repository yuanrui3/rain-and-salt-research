# Two implementations agreed and both missed a decimal tie

The [stored contrast comparison](OffsetCodesResults.md) met the neural threshold narrowly. With stamping first, 37 of 73 sites changed both normal and roughness contrasts after byte storage, the smallest passing count. With washing first, 41 did. Before rounding, [both channels changed at all 73](OffsetMaterialResults.md) in both orders. A stored difference is a property of the encoding and the calculation that feeds it.

## Why the linear control matters

For the control, roughness is 0.09 + 0.42 × depth. The common depth offset cancels in the unrounded contrast. Rounding each branch first produced one-code changes at 36 sites with stamping first and 19 with washing first. Both binary64 evaluators agreed on every byte. They also used the same decimal constants represented in binary64.

After seeing the discrepancies against rational arithmetic, we checked each input. Every disagreement occurred at a baseline stamped depth of 0.5 mm. Using exact decimal coefficients gives 0.3, which scales to 76.5 and rounds half up to 77. The binary64 sum is just below 0.3. Treating that binary64 value as an exact rational, as [specified](OffsetCodesPlan.md), yields 76. Rounding an intermediate floating-point product again can obscure the distinction.

A separate calculation with exact decimal coefficients yielded 49 changed linear roughness contrasts in each order. The apparent order difference in the binary64 control thus disappears under that arithmetic convention. The original counts stand. This diagnostic changes only the control and says nothing about viewer sensitivity or what a GPU would compute.

Run `python contact/test_offset_tie.py` to reproduce the tie and both sets of linear counts from integer depths.

The [threshold sensitivity protocol](OffsetPhasePlan.md) varies one common rounding threshold across both event orders.
