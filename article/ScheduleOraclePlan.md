# Can a separate update choice for each storm rescue a correction?

The [aggregate bounds](Schedules.md) already settle thickness against the coarse solver but leave the corresponding shading comparison open. This is a retrospective analysis of the same 164 synthetic training pairs. Keep the original assignment, all six fitted corrections, uncorrected coarse solver, both schedules and histories, all sixteen sites, neural prediction, analytic target, original reference gate and byte frost. No new training decisions, storm groups or reserved data.

For each arm, pair, schedule and response compute the original error in the wet-first minus dry-first contrast. Use thickness in mm at both reference resolutions, absolute roughness difference and Euclidean normal distance under the ten-second target. For shading average the 16 individual distances before choosing a schedule. Choices are shared by both histories and all sites of a given pair. Different responses can have different optimal schedules. The optimizer sees reference errors. It is an analysis tool only.

For each correction minus the coarse solver report the smallest possible average gap under three nested freedoms.

1. Choose one common schedule for every pair and both methods.
2. Choose a common schedule separately for each pair, still shared between methods.
3. Let the correction choose its better schedule on every pair and force the solver to take its worse schedule on that pair.

Report both individual arm means in case 3 and the numbers of pairs with negative, tied and positive gaps in that case. Lower is better. Use ±10⁻⁹ in the respective units for reported signs, no tolerance inside the optimization. The primary question is whether any fixed correction beats the solver in roughness or normals even under the third rule. Record all outcomes and distinguish whether the advantage requires different schedules. Never combine individually optimized scores as if achieved by one timing policy.

As a deliberately stronger control permit a different fitted correction on every pair as well as the third timing freedom. Report the resulting minimum gap per response and how often each correction supplies it. Break exact ties using the method order endpoint, history, schedule, both, main, scaled, then early before late. This control does not establish a learnable selector.

Check all fixed-schedule means against the published weather table to 10⁻⁹, reconstruct errors independently via endpoint residuals versus signed contrasts to 10⁻¹², verify case 3 by enumerating the four schedule pairs, and check all signs and nested inequalities. Include a small constructed case distinguishing the three freedoms. Stop interpretation if the checks fail.
