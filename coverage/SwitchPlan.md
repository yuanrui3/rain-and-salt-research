# Which coverage inputs suffice to change the normal ranking?

The first pair in replay order gave the only strict reversal on either channel in the [pair comparison](PairResults.md). Both materials reversed on normal drift. This retrospective explanation conditions on that known exception. It cannot estimate how often the mechanism occurs.

## Locked calculation

Reuse the same predictions and sites for pair zero only. For each of the four cells in order (early wet-first, early dry-first, late wet-first, late dry-first), choose reference coverage or each arm’s own predicted coverage. Apply the same choice to both arms. Keep the frost code and every other input for each arm fixed. Enumerate all 16 subsets of cells receiving predicted coverage. These hybrids are diagnostic interventions on the renderer and may not describe attainable weather.

Report every higher-minus-lower normal RMS drift difference for both materials using the [existing score](PairPlan.md). Use the existing ±1e−9 tie band. Confirm agreement within 1e−12 against a second implementation using the independent shader for every subset. Verify empty and full differences against the previous calculation and the published rounded margins. Confirm that toggling a cell with identical coverage in both sources in both arms leaves the result unchanged. Stop on failed checks.

For each material list all inclusion-minimal subsets that yield a strictly negative difference, checking every proper subset. List the intersection of all reversing subsets to identify any cell that every reversal needs. Count strict reversals, ties and positive differences. Check whether any addition of one more predicted cell to a reversing subset destroys the reversal, including by a tie. Do not infer that one cell always suffices from the two known endpoint signs. Preserve empty intersections and all negative results.
