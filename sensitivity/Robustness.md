# Does the small material ranking reversal depend on a particular light or surface?

## Scope

The [shading comparison](Lighting.md) is complete. We already know the aggregate ordering. This diagnostic is post hoc. It cannot establish superiority of a renderer. Freeze these choices before computing any group results. Keep the predictions, materials, numerical steps, 512 training nights, registered probes and twelve original directions unchanged. Do not use the test or longer nights. No model selection, tuning, relabeling or new groups.

## Unit and contrasts

For each cell form absolute signed interaction error against the same analytic target and subtract the table error from the neural error. Negative means lower neural error. Retain the sign of this paired difference. Average points and directions within a night before comparing nights. Do this separately for both replay steps, both light groups and all three state sources. Reproduce the full-sample differences from the printed report to absolute tolerance 1.1e-10 before interpreting the decomposition.

Use an absolute dead band of 1e-10 throughout. Report the mean and median paired difference, counts of lower, tied and higher night errors, and the same mean within each of the four fixed surface phases. Phase is night ID modulo four. The four phases use different sets of nights, so a difference across phases cannot isolate surface variation. Also give each individual direction's mean, with no averaging across the two groups. No bootstrap of points, lights or branches.

## Influence check

For each cell omit each surface phase in turn, keeping the other three. Separately omit each single direction from the group in turn. Do not change the fitted models. Report the full range of retained means for each type of omission. Compare the sign of every retained mean to that cell's original sign. Treat a tie after omission as loss of a strict ranking. Report the number of preserved, tied and reversed outcomes. Call the observed preference stable to single omissions only if the full mean has a strict sign and every one of these retained means has the same strict sign. State all exceptions and do not infer statistical significance.

Compute each omission both by indexing the retained observations and by subtraction from full sums. Verify each full mean from equal-weight direction and phase summaries. Independently reconstruct the signed four-branch contrast with a direct scalar expression at both endpoint probes. Keep all negative results. If any check fails, stop interpretation.
