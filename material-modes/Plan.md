# Can the better endpoint material miss a change on the same inputs?

The fitted [table](../lookup/README.md) had lower mean endpoint angle error than the network on synthetic windshield histories. The [network](../penalties/Choice.md) had lower RMS error in the signed change of normal contrasts on a different grid. The inputs, response and metric all changed. Here we change only the response, using squared Euclidean distance throughout. The drift ordering is already known. This is an explanatory analysis of an existing finite population.

## Fixed inputs

Use the exact [code grid](../penalties/Codes.md) and [fitted table comparison](../penalties/Table.md), including the original analytic target and frozen neural checkpoint. Construct the two candidate fields with the existing checked patch routines. Rebuild only the same table from the existing calibration procedure. No tuning, reserved cases, synthetic storms, additional training or new surface phases. Compare all 6,906,894 ordered quadruples and the 94,178 with absolute schedule shift one separately. Keep every repetition. Never substitute uniform weighting of distinct codes for their frequency among endpoints.

Each branch supplies one code in 0 through 217, divided by 255. Use the 16 registered sites of the phase-zero patch and coverage one. At each site let x, y, u, v now denote candidate minus analytic errors at the corresponding four codes. The codes satisfy x_code + v_code = y_code + u_code. The errors need not. Use scalar roughness and three-component tangent-frame unit normals separately. Do not renormalize differences or convert them to angles.

## Accounting

Per quadruple and site take the following four signed components.

    level       (x + y + u + v) / 4
    history     (y − x + v − u) / 4
    schedule    (u − x + v − y) / 4
    interaction (v − u − y + x) / 4

Report the mean squared length of each. Their sum must equal the mean squared endpoint error, with all four endpoints equally weighted. Sixteen times the interaction energy must recover the published squared drift error. Also report the mean squared error in the history contrast across both schedules, four times the sum of history and interaction energies. Report table minus network differences for all quantities. Keep raw squared units. The identity partitions error on the comparison grid. It does not identify why either approximation learned a particular response.

## Decision and checks

Compare the two methods at endpoints and on the signed drift within each channel and each case set. A strict reversal requires opposite signs beyond 10⁻¹⁴ in both squared losses. Report a tie within that tolerance. The primary question is whether the table wins endpoints and loses drift for normals over all quadruples. Give separate answers for one-code shifts and roughness. Retain negative findings. No cross-channel score, physical transfer, timing or visible image claim.

Before opening the new endpoint results, exhaust short constructed scalar and vector sequences including constant, affine and curved errors. Check endpoint multiplicity, the four pure components, cancellation, schedule reversal, one-code inclusion and the decision threshold. For the real grid, compute the components by conditioning on the schedule shift. Independently verify with an explicit enumeration of all ordered code tuples using blocks of bounded size or an equivalent diagonal-sum construction with separate one-code checks. Require exact counts, mean squared agreement within 10⁻¹⁵ and identical decisions. Check the previously reported drift RMS against the archived values within 10⁻¹⁰. Withhold the ranking on any failed check. Publish this design before evaluating the material fields.
