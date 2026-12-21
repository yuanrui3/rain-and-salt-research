# Does the frequency of an early update change the comparison?

This is a retrospective interpretation of the [published error rows](../penalties/weather.txt). The unequal early and late margins are known. No change to the [primary decision](../penalties/Plan.md), training loss, forecasts, numerical tolerance or samples. We specify the simultaneous comparison before computing thresholds.

## Which errors could improve together?

Consider an evaluation in which the early schedule is selected with probability p, independently of the storm. Use the same schedule in both histories, all channels and all methods. This is expected loss under a common choice of schedule. It does not describe blending two predicted states.

Hold the corrections fixed. Compare the higher weight (both) to each of the lower weight (main), the scaled control and the coarse solver. Keep the same 164 pairs. Use the absolute error of the signed thickness response under the ten-second and two-second references, the roughness response error and the normal vector response error. These are four comparisons in different units. Require improvement in **every** comparison. Report each constraint and their intersection against each control and both weighting controls together. Include p = 0, 1/2 and 1. If a set is empty, preserve that result. The two references reuse predicted states.

For each comparison let a and b be the early and late errors of the higher weight minus those of the control. Require

    p a + (1 − p) b < −10⁻⁹.

This is the original strict numerical margin applied to a different distribution of evaluation schedules. Use rational arithmetic. Treat each archive value printed with eleven decimal places as uncertain by half a unit of the last printed digit. Also compute intervals guaranteed under all allowed roundings and intervals possible under some rounding. Use separate intervals for printed inputs. The bounds do not account for sampling uncertainty. Check the shared higher-weight entries when combining constraints.

## Why this cannot rescue a failed primary test

Recover the two material drift comparisons, the endpoint and ice-count safeguards and the two earlier primary decisions directly from the same archive. Those quantities keep their original definitions. Ask which comparisons remain failed for every p. Retain all controls and do not claim a preferred schedule.

Verify the boundaries independently by intersecting an ordered list of exact breakpoints and testing open segments and their endpoints. Compare at least 1,001 rational weights with direct weighted errors, including separate rounding perturbations, and check every printed average. Include constant gaps, ties, a strict endpoint, an empty intersection and a bounded interval. Do not use these summaries to estimate a schedule selected adaptively from storm state.
