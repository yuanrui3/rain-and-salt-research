# Does subdividing a skip change the predicted effect of weather order?

We fixed this training diagnostic after the [update study](../transition/README.md) and [loss analysis](../scope/README.md). The earlier development results already showed subdivision drift. The new question is whether the drift changes the **difference between two histories** at fixed material coordinates and whether that effect can be measured separately from a shared error.

## Matched inputs

Reuse only the 512 training pairs from the update study. The first history is wet first, the second dry first. Preserve all blocks, durations and common forcing. Compare one call per constant block with eight equal calls per block. Do not insert new data or images between calls. Score after the common block and again after the warm washout. Neither endpoint may be selected based on results.

Reuse the published ten-second reference for both schedules. Independently replay two-second labels and keep those fixed across schedules as a sensitivity check. Replay the two-second recurrence separately in scalar form on both orders of pairs 0, 127, 256 and 511 at every block end. Check within 1e−10. Require ten-second labels and the 60-second control to agree across schedules within 1e−12 since every subdivision is an integer number of such steps. Check the same tolerance for the continuous control. Preserve any failure.

Run the unmodified hourly coarse update, existing residual correction trained once on these same pairs, 60-second solver and continuous solution. Include the ten-second state as a control for the material comparison. Some eight-way segments are shorter than the original fitting examples. Do not adapt the fit or select models on this run.

## Endpoints

Use the [four-cell decomposition](../scope/README.md). At one site form the wet-first minus dry-first contrast at each schedule. Report the RMS change in this contrast across schedules, equal to four times the RMS interaction coefficient. Report all four coefficient RMS values for thickness, roughness and the normal vector. Check the squared identities against direct differences to absolute tolerance 1e−12. Vector distances are Euclidean, with the three squared components summed. Average over all registered samples and whole pairs equally. A shared physical target must cancel in the interaction. As a negative control deliberately assign the two-second target to the split schedule only and predict both references exactly. Report the resulting apparent raw schedule disagreement even though reference errors vanish.

Report thickness endpoint and signed order-effect MAE by schedule, and order-effect MAE among the original near-ties (absolute ten-second difference at most 0.02 mm). Keep separate counts of false ice above 0.2 mm where the target is liquid and missed ice where the target exceeds 0.2 mm. Report errors of the signed order effect against the fixed two-second labels too.

Use the original [packing and material interface](../shelter/check.py), phase seed 100, and the 16 fixed UV centres per branch. The analytic surface receives ten-second packed frost. The frozen neural material receives the predicted packed frost. Both receive each branch's ten-second coverage gate, held fixed across schedules. Report mean signed-response errors in roughness and normals over all samples, with separate errors on sites supported in both orders and on sites supported in only one. Both-clear sites must output the exact base. Retain raw frost mismatches between schedules before masking and count how many occur under a closed gate. Leave empty means unavailable.

## Interpretation

Nonzero order-response drift on coarse or learned updates with negligible drift under the numerical controls would demonstrate that the metric has something to detect. Zero response drift alone cannot certify accuracy. This comparison uses a constructed analytic surface and already inspected weather. It gives no validation of a new loss, player effects, transfer, real imagery or runtime savings. All choices of equations and models stay fixed.
