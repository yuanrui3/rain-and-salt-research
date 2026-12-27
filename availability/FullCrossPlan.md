# Does the assigned material ranking survive crossing phases with sample grids?

Freeze before any new crossed scores. This is a retrospective diagnostic on all 512 previously used training nights from [the lighting comparison](../sensitivity/Robustness.md). The assigned results are known. No held-out nights, new assets, calibration, changes to the forecast fit or inference about new surfaces. Replace the proposed [random subsample](Crossing.md) with complete enumeration. No seed or sampling uncertainty is needed.

## Measurements

Use both existing replay steps, both light groups and all three state sources independently, giving twelve comparisons. Match the original signed weather-by-action interaction and analytic target. Compute absolute error per probe and light after the signed contrast, then subtract lookup error from neural error. Keep all 64 probes and all lights within a group equally weighted. Negative values favor the network. Average within a night before averaging nights. Keep the two replay resolutions separate.

For every night i, evaluate all 16 cells yᵢ(p,g) using wave phases 100–103 and the four original coordinate sets independently. Match target and both methods at identical coordinates, phase, lights and action times. Keep the original weather inputs, quantization and all material parameters fixed. No tuning, omission or replacement. Process one cell at a time if necessary. Stop on any missing or nonfinite cell.

## Primary and explanatory comparisons

Let k be i modulo four with indices starting at zero. Report A = yᵢ(k,k), D = mean of the four diagonal cells, P = mean over phases with grid k, G = mean over grids with phase k, and F = mean over the full square. Report their equal-night means to twelve decimal places. The primary question for each comparison is whether A and F have the same strict mean sign. Treat absolute values through 10⁻¹⁰ as ties and report all changes including ties. Never pool configurations to declare a winner.

Decompose F−A into D−A (redistributing paired surfaces across nights) and F−D (removing phase and grid pairing). Separately report P−A, G−A and F−P−G+A. These contrasts are descriptive and can cancel. Include counts of nights with lower, tied and higher F relative to A and the extrema of the 16 cell means. A universal strict preference over the finite grid requires all 16 means strictly on the same side of zero. These checks do not estimate perceptual differences.

## Audit before interpretation

Recover all twelve assigned means from the archived omission table within 1.1 × 10⁻¹⁰. Recompute both endpoint probes per cell on the first and last night of each assigned group with direct scalar signed sums, checking within 10⁻¹⁰. Verify phase and coordinate indexing independently against the original generator on the diagonal and check off-diagonal features directly. Rebuild F and D by regrouping nights within cells. Verify both decompositions per night and overall within 10⁻¹⁰. First check the aggregator on fabricated constant, phase-only, grid-only, diagonal-only and assignment-dependent scores with known exact means and deliberate missing cells. A failed gate blocks interpretation. Preserve negative results.