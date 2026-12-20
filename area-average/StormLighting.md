# Does changing the update time also disturb the predicted light response?

The [timing study](../penalties/README.md) found less drift in ice thickness and more in two material channels at the higher training weight. The [contact test](LitResults.md) showed that comparing differently sampled signals can reverse model rankings. We now ask whether the timing pattern persists when the **same** spatial measurement is applied to every branch after lighting, and whether the more stable prediction is closer to its reference.

## Scope fixed before light scores

Publish this follow-up before computing the new light measurements. Reuse the 164 previously inspected synthetic training pairs and the original out-of-fold predictions exactly. No new groups, changes to model selection, new thresholds for success in the earlier experiments or performance claims about fresh events. The higher weight is called both, the lower main. Keep scaled and coarse as controls in all comparisons. Use the two archived schedules, weather order, physical endpoints, ten-second reference coverage gates, 16 registered sites, phase 100, frozen neural material, and both [precision settings](../penalties/Packing.md). Preserve all zero-support cases.

Use the [same 12 lamps and overhead view](Lighting.md) and the same scalar response at each site. Hold light direction fixed across compared histories and schedules. Shade the actual endpoints before differencing. For the accuracy comparison keep one **fixed** synthetic target for both precisions and schedules. Use the original reference material with the packed ten-second frost and gate from [the timing calculation](../penalties/study.py). The continuous-input variant changes only the neural material input, so the accuracy scores do not compare two equally calibrated storage systems.

For each lamp and pair, separately measure the 16 responses and their unweighted mean. Use identical sites and weights for predictions, targets, schedules and histories. The mean represents unresolved spatial detail in a finite sample. It is neither a camera point-spread model nor a mean over lamp directions.

## Readouts

At schedule s write Cₛ for predicted wet-first minus dry-first light intensity and C★ for the corresponding target contrast. Define the signed drift D = Cₗₐₜₑ − Cₑₐᵣₗᵧ. Compute the following separately with the 16 sites retained and with their intensities pooled first.

1. Drift RMS over pairs, sites if retained, and lamps in the specified group.
2. Signed response error RMS over the same units and both schedules, measured against C★.
3. RMS error of the mean of the two schedule contrasts against C★.

Weight every pair equally and give lamps equal weight within the eight planar or four off-plane directions. Average squares before taking roots. For every method, precision, group and measurement, report all three numbers. Also report the drift and signed response error by lamp. Include the previously identified [pair 30 omission](../penalties/Concentration.md) as a secondary check, zero-based on the selected set, excluding it only from scoring. Retain all 164 pairs for the primary result.

**Primary decision.** Does the higher penalty increase drift after lighting with the original packed input and all sites resolved? Call the direction reproduced across both groups only if both minus main exceeds 10⁻⁹ RMS in each group, using the earlier drift tolerance. A difference within ±10⁻⁹ is a numerical tie. Give the difference for each group, including ties or disagreement. Also compare with scaled and coarse. Report the sign of the change in accuracy separately at the same tolerance. A reduction in drift alone cannot support a claim of improved prediction. Classify the pooled, continuous and omitted-pair comparisons as diagnostics. Retain discordant lamp results.

## Two identities and checks

At each site the response mean squared error over schedules is the squared error of the schedule mean plus D²/4. Report the changes in these two contributions when going from main to both. For the spatial comparison, the resolved mean square of D equals the squared site mean plus the population variance over sites. Report changes in both contributions. Pool within each pair and lamp before aggregation. These identities separate shared error from timing sensitivity, and coherent from spatially cancelling changes.

* Reproduce the published physical timing scores and [precision report](../penalties/packing.txt) under their existing checks before interpreting lit scores. Confirm the coverage gate is the same across schedules within a history. Verify the reference target remains fixed and has zero drift. Reproduce all site normals and roughness values used for the earlier precision comparison.
* Apply [the independent light checks](signal_controls.py) at every scored endpoint including the fixed target. Check clipping signs and report counts by method and precision, preserving all clipped sites. Confirm repeated states give exactly zero drift. Apply identical spatial weights to all four cells.
* Recompute D by first subtracting across schedules in each weather history, then subtracting histories. Recompute errors using direct loops or an independently arranged reduction. Require absolute RMS agreement within 10⁻¹², squared identities within 10⁻¹⁴ and identical decisions. Validate spatial cancellation, common changes, signed contrast orientation and fixed-target accuracy using invented inputs first. Stop interpretation on any discrepancy.

This test uses the known reference coverage and a light proxy with no field calibration. It cannot distinguish a learned effect from an upstream change in the supplied state without the earlier physical and frost checks. The result measures numerical sensitivity on a fixed finite set.
