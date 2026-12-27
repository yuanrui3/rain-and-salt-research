# Does the drift comparison survive changing the random features?

This retrospective sensitivity check uses the original 164 inspected training pairs only. The [fold experiment](Results.md) changed who trained each prediction while keeping the same random features throughout. Freeze this separate study before computing other feature draws. No new storms, excluded evaluation groups, fitting choices or selection of a preferred model.

## Design

Keep the original [terminal correction](../penalties/Plan.md), ridge, standardization by fitting rows, reference coverage, neural material, sites and block schedules. Compare only main and both, sharing identical features. Cross the first four published partitions (0 through 3 in order) with seeds 18024 through 18039 inclusive. Each seed draws the same shape, scale and order of 96 random features as seed 18023. Hold each draw fixed across all folds and partitions. Reproduce the original seed separately in all four partitions and exclude it from the 64 new cells.

For each combination report higher minus lower interaction-weight drift in thickness, roughness and normal chord length, with both eight-bit and continuous frost for the two material channels. Also report the change in mean absolute thickness contrast error against the same ten-second reference, averaging equally over schedules and storms. Preserve the original 10⁻⁹ absolute tie band. Compare absolute contrast error in each arm with the uncorrected coarse solver. Keep every failure.

The primary question is whether the original joint direction (less thickness drift and greater drift in both eight-bit channels) holds across all 16 new draws with the original partition. Count this direction for each partition and precision. Also count lower, tied and higher changes for each metric across the full grid and how many seeds give both strict directions across partitions. Do not interpret counts as probabilities over storms or training methods.

## Checks and variation

For each metric decompose the centered grid into its row means, column means and residual after removing both. Report shares of total squared variation from seed, partition and the remainder. Treat constant arrays as undefined. Verify additivity and use direct pairwise differences of the row and column means for an independent calculation. Check a fabricated additive grid, pure interaction and constant grid before fitting.

Require all four original partitions to reproduce archived drifts and signs to within 1.01 × 10⁻⁹ and the original partition to reproduce archived absolute errors to within 10⁻¹⁰. Check training features on the isolated training subset, full fold coverage, agreement with the independent augmented least squares system within 10⁻⁹, equal packed bytes, and agreement of independently aggregated scores and directions. Fail closed on discrepancies. No realism, runtime or new-weather claim.
