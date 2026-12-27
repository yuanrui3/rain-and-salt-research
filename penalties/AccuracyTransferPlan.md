# Are the same material predictions also less accurate?

This is a retrospective follow-up to the [four-direction table](JointAccuracy.md) and the [coverage study](../coverage/Results.md). Nine of the 164 storm pairs combined lower thickness drift and lower thickness contrast error with increased roughness and normal drift. The pooled roughness and normal accuracy rankings and the previously reported coverage transitions are known. We do not yet know how often the increases in both drifts coincide with increases in both material errors in those nine pairs.

## Unit and primary count

Keep every storm in its original fold. Use the same reference starts, ten-second reference contrast, fixed coverage per history, byte frost, frozen neural material, 16 sites, both orderings and both schedules. The comparison is higher minus lower interaction weight. Recover the nine cases from the original four labels on this replay. The primary result is how many of those nine also have strictly higher average absolute roughness contrast error and strictly higher average normal contrast error. Report both the nine-pair and 164-pair denominators. An empty intersection would refute a within-pair example of all six changes in this cohort. A nonempty one would establish an example, not prevalence on new storms.

## Measures

At each site subtract dry-first from wet-first for a schedule. Subtract the analytic material contrast rendered from reference states under the same packed interface. Use absolute residual for roughness and Euclidean residual length for the three components of a normal contrast. Average lengths over all 16 sites and both schedules to get each pair's response errors. Retain closed gates. Use the existing RMS drift definition and an absolute 10⁻⁹ tie band for every change. Do not substitute endpoint errors, squared averages or a comparison against the neural material's own reference output.

## Alternatives and controls

Repeat under predicted coverage and with the analytic material, crossing both factors in the [existing four cases](../coverage/Plan.md). Hold the target fixed. Do not use continuous frost, extra schedules or new data. Keep the original nine fixed for transfer. For each case report the complete 3 × 3 table of material error changes within those nine, the count retaining both drift increases, and the intersection with both errors increasing. Across all 164 report the number with all six changes, including new cases outside the original nine. Report how many original nine had positive reference coverage on both, one or neither history. The denominator stays fixed.

## Checks

Use one instrumented training invocation through the existing coverage reader. Preserve the original order and immutable input keys. Verify the primary membership by the scalar four-cell calculation against the previous classifications. Reconcile all pair counts with the previous drift transitions for both materials. Reproduce the pooled response errors for both arms in all four cases from the archived coverage report within 10⁻⁹ absolute. Independently compute the site residuals from history errors before taking their difference. Check all pair values within 10⁻¹² and every direction. Test with constructed cancellation, vector sign change, common endpoint bias, closed support and reversed order. Record failed checks before revisions. Do not tune the masks, threshold, fit or group. No inference about perceptual quality, the game or independent measurements.
