# Two implementations agreed and both missed a decimal tie

The [stored contrast comparison](OffsetCodesResults.md) met the neural threshold narrowly. With stamping first, 37 of 73 sites changed both normal and roughness contrasts after byte storage, the smallest passing count. With washing first, 41 did. Before rounding, [both channels changed at all 73](OffsetMaterialResults.md) in both orders. A stored difference is a property of the encoding and the calculation that feeds it.

## Why the linear control matters

For the control, roughness is 0.09 + 0.42 × depth. The common depth offset cancels in the unrounded contrast. Rounding each branch first produced one-code changes at 36 sites with stamping first and 19 with washing first. Both binary64 evaluators agreed on every byte. They also used the same decimal constants represented in binary64.

After seeing the discrepancies against rational arithmetic, we checked each input. Every disagreement occurred at a baseline stamped depth of 0.5 mm. Using exact decimal coefficients gives 0.3, which scales to 76.5 and rounds half up to 77. The binary64 sum is just below 0.3. Treating that binary64 value as an exact rational, as [specified](OffsetCodesPlan.md), yields 76. Rounding an intermediate floating-point product again can obscure the distinction.

A separate calculation with exact decimal coefficients yielded 49 changed linear roughness contrasts in each order. The apparent order difference in the binary64 control thus disappears under that arithmetic convention. The original counts stand. This diagnostic changes only the control and says nothing about viewer sensitivity or what a GPU would compute.

Run `python contact/test_offset_tie.py` to reproduce the tie and both sets of linear counts from integer depths.

The [threshold sensitivity protocol](OffsetPhasePlan.md) varies one common rounding threshold across both event orders.

## How much does the threshold matter?

The [exact sweep](OffsetPhaseResults.md) missed the 90% criterion. At the usual half-up threshold both neural comparisons passed. Only 4.91% of the threshold interval passed in both orders. The graph shows where the two orders pass at the same threshold.

![The stamp-first majority passes over 4.91% of the threshold interval, wash-first over 23.24%, and both over 4.91%.](offset_phase.svg)

Run `python contact/offset_phase_figure.py` to reconstruct the primary neural intervals on a common integer scale and check their lengths against the report.

The [diffuse lighting protocol](OffsetLightPlan.md) asks whether rounding normal components introduces more error in a lighting contrast than the signal from the common depth offset.

The [results](OffsetLightResults.md) show that storage error exceeded the change in diffuse contrast in both orders for the neural and analytic materials. A supplementary [scalar check](audit_offset_light.py) recovered all twelve rows with three equally spaced lamps on one ring. Their vertical component is √b from the protocol. This matches the vertical second moment, and the three azimuths cancel all mixed terms and split the horizontal energy equally. The rule applies to squared linear responses when all branches face every lamp. Run `python contact/audit_offset_light.py`.

The [bounded slope protocol](OffsetSlopePlan.md) tests whether two signed slope components can preserve the diffuse response at a smaller payload.

The [two-byte results](OffsetSlopeResults.md) passed in both neural orders. A [supplementary calculation](SlopeConeBound.md) derived before scoring uses the lamp distribution to bound RMS error. It gives a sufficient width without fitting additional codes. Run `python contact/audit_offset_slope.py` to reproduce all 36 RMS triplets with decimal rounding and three lamps.

The [bilinear sampling protocol](OffsetFilterPlan.md) compares slopes with transverse components at the same byte count. A restricted-range control separates the choice of coordinates from the choice of range.

The [filtered results](OffsetFilterResults.md) show a large effect of range and a smaller effect of coordinates in both neural orders. The analytic comparison reverses the coordinate ranking when washing comes first.

![In both orders the two bounded encodings fall below the signal while full-range components exceed it.](offset_filter.svg)

Run `python contact/audit_offset_filter.py` for the independent decimal and three-lamp check and `python contact/offset_filter_figure.py` to rebuild the figure.
