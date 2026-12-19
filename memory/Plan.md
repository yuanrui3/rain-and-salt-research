# What can an arrival snapshot predict about a future action?

## Before computing collisions

This exploratory diagnostic reuses the [weather and defrost study](../interaction/Plan.md). Earlier aggregate action responses and individual example rows have been inspected. Freeze the following rules before counting collisions. Read only the first 512 training pairs from each synthetic windshield export. Reuse the earlier input checks. Do not generate, fit or select any model.

Imagine a predictor restarted at arrival. It gets the common initial glass temperature, unordered prior weather blocks, common ending, elapsed time, surface coordinates and phase, the next 180 seconds of forcing, a choice of parked or idle with automatic defrost, and a single arrival frost code. It receives no previous ordering, hidden state, observation after arrival or branch identifier. The two orders have identical allowed inputs for each action whenever their codes coincide. The code is a hypothetical storage rule, not a description of engine saves.

## Test

The primary code is min(255, floor(256 times the two-second arrival value)). Repeat with 0, 12 and 16 bits using the same saturating binary partition, and with exact exported floating point equality. Include zero and one. The zero-bit control removes the arrival measurement. A second control appends the true weather-order bit. Do not assume a practical predictor can invert any code.

For one night let A and B be the two signed action responses (idle minus parked) under opposite orders. At identical inputs, a deterministic predictor must produce a common action response C. By the triangle inequality its mean absolute response error over the two orders is at least |A−B|/2. The same inequality holds for vectors with Euclidean distance. The error in the predicted interaction itself is |A−B| because the predicted interaction is zero. A shared midpoint attains the first bound for unconstrained response predictions. A physical model may have additional constraints. Distinct codes contribute zero to this lower bound, even when the actual error would be large.

Use the two-second scalar and the two-second analytic material as the reference. Measure signed roughness response and the three-component change of unit normals at the same 64 coordinates in all four arms. Use the fixed seed and full support from the earlier comparison. Take the norm after subtracting responses. Average sites within a night. Report collisions, the three lower bounds averaged over all 512 nights and separately over collisions. An empty subset has no conditional score. Report the number of equal codes in the highest bin for each positive finite bit depth. Keep the same denominator for all marginal bounds.

## Sensitivity and controls

Repeat the entire calculation with ten-second inputs and targets. For each resolution count the intersection and symmetric difference of the two collision sets. On the intersection, count scalar interactions whose absolute two-second value exceeds both 1e-12 and the absolute discrepancy from ten seconds. Also report the two-second contribution to each all-night bound from the intersection alone. A comparison across integration steps does not establish convergence.

Independently recover code equality from scalar integer ratios, compare all interactions to direct scalar sums, verify the analytic material by trigonometry at the first and last coordinate, and verify the midpoint identity on all three response types. Check the zero-bit control against the earlier report, the order-bit control for zero collisions and the nested collision sets and nonincreasing marginal bounds. Test boundary values and the triangle inequality away from the midpoint. If any check fails withhold interpretation. If no primary collision with a resolved scalar interaction survives both steps, report the lack of robust evidence. Even a positive result would apply only to this input restriction on these examples. It cannot establish that additional precision suffices, that learning is necessary or that the effects are visible.
